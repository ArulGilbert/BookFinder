import cv2
import numpy as np
import pytest

from benchmarks.detection import DetectionTotals, polygon_iou
from experiments.detection.bf02_opencv_baseline.methods import METHODS, Params


def shelf(angle=0.0, lying=False):
    """Ten flat-coloured spines on a dark background, with their true outlines."""
    rng = np.random.default_rng(4)
    image, quads, x = np.full((640, 640, 3), 25, np.uint8), [], 60
    for _ in range(10):
        width = int(rng.integers(35, 65))
        cv2.rectangle(image, (x, 120), (x + width - 1, 520), rng.integers(70, 255, 3).tolist(), -1)
        quads.append([[x, 120], [x + width, 120], [x + width, 520], [x, 520]])
        x += width
    matrix = cv2.getRotationMatrix2D((320, 320), angle + (90 if lying else 0), 1)
    image = cv2.warpAffine(image, matrix, (640, 640), borderValue=(25, 25, 25))
    return image, list(cv2.transform(np.array(quads, np.float32), matrix))


@pytest.mark.parametrize(("angle", "lying"), [(0, False), (6, False), (-6, True), (0, True)])
def test_profile_finds_clean_spines_in_any_orientation(angle, lying):
    image, truth = shelf(angle, lying)
    totals = DetectionTotals()
    totals.add(polygon_iou(list(METHODS["profile"](image, Params())), truth, 640, 640), 0.5)
    assert totals.summary()["recall"] >= 0.8


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("value", [0, 128])
def test_blank_image_gives_no_books(method, value):
    quads = METHODS[method](np.full((640, 640, 3), value, np.uint8), Params())
    assert quads.shape == (0, 4, 2)


@pytest.mark.parametrize("method", METHODS)
def test_non_square_image_is_accepted(method):
    image, _ = shelf()
    assert METHODS[method](image[100:540], Params()).shape[1:] == (4, 2)
