"""Detection metrics for polygon predictions."""

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
from pycocotools import mask as coco_mask
from scipy.optimize import linear_sum_assignment

Polygon = np.ndarray  # shape (n, 2), pixels


def polygon_iou(
    predicted: Sequence[Polygon], truth: Sequence[Polygon], height: int, width: int
) -> np.ndarray:
    """Mask IoU for every prediction and ground-truth pair."""
    if not len(predicted) or not len(truth):
        return np.zeros((len(predicted), len(truth)))

    def encode(polygons: Sequence[Polygon]) -> list:
        flat = [[np.asarray(p, dtype=float).reshape(-1).tolist()] for p in polygons]
        return [coco_mask.merge(coco_mask.frPyObjects(f, height, width)) for f in flat]

    return np.asarray(coco_mask.iou(encode(predicted), encode(truth), [0] * len(truth)))


def match(iou: np.ndarray, threshold: float) -> list[tuple[int, int]]:
    """One-to-one matches with IoU at or above the threshold, as many as possible."""
    if iou.size == 0:
        return []
    allowed = iou >= threshold
    rows, cols = linear_sum_assignment(-(allowed * (1.0 + iou)))
    return [(int(r), int(c)) for r, c in zip(rows, cols, strict=True) if allowed[r, c]]


@dataclass
class DetectionTotals:
    """Adds up matches over many images."""

    predicted: int = 0
    truth: int = 0
    matched_iou: list[float] = field(default_factory=list)

    def add(self, iou: np.ndarray, threshold: float) -> list[tuple[int, int]]:
        pairs = match(iou, threshold)
        self.predicted += iou.shape[0]
        self.truth += iou.shape[1]
        self.matched_iou += [float(iou[p]) for p in pairs]
        return pairs

    def summary(self) -> dict[str, float | int]:
        hits = len(self.matched_iou)
        precision = hits / self.predicted if self.predicted else 0.0
        recall = hits / self.truth if self.truth else 0.0
        f1 = 2 * precision * recall / (precision + recall) if hits else 0.0
        return {
            "books": self.truth,
            "predicted": self.predicted,
            "matched": hits,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "mean_matched_iou": round(float(np.mean(self.matched_iou)), 4) if hits else 0.0,
        }
