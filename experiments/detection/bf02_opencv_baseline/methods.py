"""Classical book-spine detectors. Each returns quadrilaterals of shape (n, 4, 2) in image pixels."""

from dataclasses import dataclass

import cv2
import numpy as np
from scipy.signal import find_peaks


@dataclass(frozen=True)
class Params:
    clahe: float = 2.0  # local contrast limit
    prominence: float = 0.06  # separator strength, relative to the strongest column
    min_width: float = 0.012  # spine thickness, as a fraction of the image side
    max_width: float = 0.2
    min_height: float = 0.2  # spine length, same units
    max_skew: float = 12.0  # degrees searched either side
    colour_weight: float = 0.5  # colour edges compared with brightness edges
    band_level: float = 0.35  # row energy that counts as part of a shelf row


NO_BOXES = np.zeros((0, 4, 2), dtype=np.float32)


def edge_maps(image: np.ndarray, p: Params) -> tuple[np.ndarray, np.ndarray]:
    """Brightness and colour edge strength across x and across y."""
    lab = cv2.cvtColor(cv2.GaussianBlur(image, (3, 3), 0), cv2.COLOR_BGR2LAB)
    light = cv2.createCLAHE(p.clahe, (8, 8)).apply(lab[..., 0])
    channels = [(light, 1.0), (lab[..., 1], p.colour_weight), (lab[..., 2], p.colour_weight)]
    dx = sum(w * np.abs(cv2.Sobel(c, cv2.CV_32F, 1, 0)) for c, w in channels)
    dy = sum(w * np.abs(cv2.Sobel(c, cv2.CV_32F, 0, 1)) for c, w in channels)
    return np.minimum(dx, 255), np.minimum(dy, 255)


def rotation(size: tuple[int, int], degrees: float) -> np.ndarray:
    height, width = size
    return cv2.getRotationMatrix2D((width / 2, height / 2), degrees, 1.0)


def sharpness(edges: np.ndarray, degrees: float) -> float:
    """High when edges line up in columns after rotating by the given angle."""
    height, width = edges.shape
    turned = cv2.warpAffine(edges, rotation((height, width), degrees), (width, height))
    profile = turned[height // 5 : -height // 5].mean(0)
    return float(np.square(np.diff(profile)).sum())


def find_skew(edges: np.ndarray, limit: float) -> tuple[float, float]:
    """Best (score, angle), searched coarsely and then finely."""
    small = cv2.resize(edges, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    _, coarse = max((sharpness(small, a), a) for a in np.arange(-limit, limit + 0.1, 2.0))
    return max((sharpness(small, a), a) for a in coarse + np.arange(-1.5, 1.6, 0.5))


def bands(edges: np.ndarray, p: Params) -> list[tuple[int, int]]:
    """Row ranges that hold upright books."""
    height = edges.shape[0]
    energy = cv2.GaussianBlur(edges.mean(1).reshape(-1, 1), (1, 0), sigmaX=1, sigmaY=height * 0.01).ravel()
    active = np.concatenate([[0], (energy > p.band_level * np.percentile(energy, 95)).astype(int), [0]])
    starts, ends = np.flatnonzero(np.diff(active) == 1), np.flatnonzero(np.diff(active) == -1)
    return [(int(a), int(b)) for a, b in zip(starts, ends, strict=True) if b - a >= p.min_height * height]


def upright(image: np.ndarray, p: Params) -> tuple[np.ndarray, np.ndarray]:
    """Edge map turned so spines stand vertically, and the 2x3 matrix that maps back."""
    dx, dy = edge_maps(image, p)
    side = image.shape[0]
    standing, lying = find_skew(dx, p.max_skew), find_skew(np.rot90(dy), p.max_skew)
    edges, (_, angle) = (dx, standing) if standing[0] >= lying[0] else (np.rot90(dy).copy(), lying)
    forward = np.vstack([rotation(edges.shape, angle), [0, 0, 1]])
    if standing[0] < lying[0]:  # np.rot90 sends (x, y) to (y, side - 1 - x)
        forward = forward @ np.array([[0, 1, 0], [-1, 0, image.shape[1] - 1], [0, 0, 1.0]])
    turned = cv2.warpAffine(edges, rotation(edges.shape, angle), (edges.shape[1], side))
    return turned, np.linalg.inv(forward)[:2]


def to_quads(boxes: list[tuple[float, float, float, float]], back: np.ndarray) -> np.ndarray:
    if not boxes:
        return NO_BOXES
    corners = np.array(
        [[(x1, y1), (x2, y1), (x2, y2), (x1, y2)] for x1, y1, x2, y2 in boxes], dtype=np.float32
    )
    return cv2.transform(corners, back)


def detect_profile(image: np.ndarray, p: Params) -> np.ndarray:
    """Deskew, find shelf rows, then treat strong edge columns as gaps between spines."""
    edges, back = upright(image, p)
    side, boxes = edges.shape[1], []
    for top, bottom in bands(edges, p):
        profile = cv2.GaussianBlur(edges[top:bottom].mean(0).reshape(1, -1), (0, 0), 1.2).ravel()
        peaks, _ = find_peaks(
            profile, distance=max(2, int(p.min_width * side)), prominence=p.prominence * profile.max()
        )
        for left, right in zip(peaks[:-1], peaks[1:], strict=True):
            if p.min_width * side <= right - left <= p.max_width * side:
                boxes.append((left, top, right, bottom))
    return to_quads(boxes, back)


def detect_lines(image: np.ndarray, p: Params) -> np.ndarray:
    """Pair neighbouring long, nearly vertical line segments."""
    edges, back = upright(image, p)
    side = edges.shape[1]
    binary = (edges > np.percentile(edges, 88)).astype(np.uint8) * 255
    shortest, gap = p.min_height * side, side * 0.02
    found = cv2.HoughLinesP(binary, 1, np.pi / 360, 60, minLineLength=shortest, maxLineGap=gap)
    if found is None:
        return NO_BOXES
    segments = []
    for x1, y1, x2, y2 in found.reshape(-1, 4):
        if abs(x2 - x1) <= 0.07 * abs(y2 - y1):
            segments.append(((x1 + x2) / 2, min(y1, y2), max(y1, y2)))
    segments.sort()
    merged: list[tuple[float, float, float]] = []
    for x, top, bottom in segments:
        if merged and x - merged[-1][0] < p.min_width * side:
            last = merged[-1]
            merged[-1] = (last[0], min(top, last[1]), max(bottom, last[2]))
        else:
            merged.append((x, top, bottom))
    boxes = []
    for (xa, ta, ba), (xb, tb, bb) in zip(merged[:-1], merged[1:], strict=True):
        overlap = min(ba, bb) - max(ta, tb)
        if xb - xa <= p.max_width * side and overlap >= p.min_height * side * 0.5:
            boxes.append((xa, (ta + tb) / 2, xb, (ba + bb) / 2))
    return to_quads(boxes, back)


def detect_contours(image: np.ndarray, p: Params) -> np.ndarray:
    """Cut the image along strong edges and keep long, thin regions."""
    dx, dy = edge_maps(image, p)
    side = max(image.shape[:2])
    strength = cv2.max(dx, dy)
    walls = cv2.morphologyEx(
        (strength > np.percentile(strength, 82)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)
    )
    contours, _ = cv2.findContours(1 - walls, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    quads = []
    for contour in contours:
        rect = cv2.minAreaRect(contour)
        short, long = sorted(rect[1])
        filled = cv2.contourArea(contour) / max(short * long, 1)
        if p.min_width <= short / side <= p.max_width and long / side >= p.min_height and filled > 0.35:
            quads.append(cv2.boxPoints(rect))
    return np.array(quads, dtype=np.float32) if quads else NO_BOXES


METHODS = {"contours": detect_contours, "lines": detect_lines, "profile": detect_profile}
