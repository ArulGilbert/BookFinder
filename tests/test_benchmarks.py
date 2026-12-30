import numpy as np
import pytest

from benchmarks.detection import DetectionTotals, match, polygon_iou
from benchmarks.splits import group_split


def square(x, y, size=10):
    return np.array([[x, y], [x + size, y], [x + size, y + size], [x, y + size]])


def test_split_keeps_groups_together_and_loses_nothing():
    groups = {f"img{i}": f"scene{i % 7}" for i in range(50)}
    split = group_split(groups, 0.4, seed=1)
    dev, test = (set(split[k]) for k in ("dev", "test"))
    assert dev | test == set(groups) and not dev & test
    assert not {groups[i] for i in dev} & {groups[i] for i in test}
    assert 10 <= len(test) <= 30


def test_split_is_repeatable_and_ignores_input_order():
    groups = {f"img{i}": f"scene{i % 9}" for i in range(40)}
    assert group_split(groups, 0.5, 3) == group_split(dict(reversed(groups.items())), 0.5, 3)


def test_split_rejects_bad_fraction():
    with pytest.raises(ValueError):
        group_split({"a": "b"}, 1.0, 0)


def test_iou_identical_disjoint_and_half():
    iou = polygon_iou([square(0, 0), square(50, 50), square(5, 0)], [square(0, 0)], 100, 100)
    assert iou[0, 0] == pytest.approx(1)
    assert iou[1, 0] == 0
    assert iou[2, 0] == pytest.approx(1 / 3, abs=0.05)


def test_match_is_one_to_one_and_prefers_more_matches():
    assert len(match(np.array([[0.9], [0.8]]), 0.5)) == 1
    # Greedy matching would take 0.9 first and leave the second book unmatched.
    assert match(np.array([[0.9, 0.6], [0.7, 0.0]]), 0.5) == [(0, 1), (1, 0)]


def test_totals_with_misses_and_empty_images():
    totals = DetectionTotals()
    totals.add(np.array([[0.8, 0.0], [0.0, 0.1]]), 0.5)
    totals.add(polygon_iou([], [square(0, 0)], 20, 20), 0.5)
    totals.add(polygon_iou([square(0, 0)], [], 20, 20), 0.5)
    result = totals.summary()
    assert (result["books"], result["predicted"], result["matched"]) == (3, 3, 1)
    assert result["recall"] == pytest.approx(1 / 3, abs=1e-3)
