import numpy as np
import pytest

from benchmarks.text import main_title, normalize
from experiments.matching.bf17_fuzzy_matching.methods import METHODS, word_weights
from experiments.matching.bf17_fuzzy_matching.run import scene_groups, threshold_for


def test_normalize_handles_case_accents_and_punctuation():
    assert normalize("  L\u2019Amour & D\u00c9J\u00c0-vu!  ") == "lamour and deja vu"


def test_normalize_keeps_indian_vowel_signs():
    with_signs = "\u0baa\u0bca\u0ba9\u0bcd\u0ba9\u0bbf"
    assert normalize(with_signs) != normalize("\u0baa\u0ba9\u0ba9")


def test_main_title_drops_the_subtitle_but_never_returns_nothing():
    assert main_title("Sapiens : a brief history") == "Sapiens"
    assert normalize(main_title("(Untitled)")) == "untitled"


@pytest.mark.parametrize("name", METHODS)
def test_matchers_prefer_the_right_title_and_agree_on_shapes(name):
    titles = ["the hobbit", "war and peace", "emma"]
    texts = ["tolkien the hobbit", "tolstoy war and peace", ""]
    options = {"weights": word_weights(titles), "workers": 1}
    matrix, own = METHODS[name](texts, titles, titles, **options)
    assert matrix.shape == (3, 3)
    assert matrix[0].argmax() == 0 and matrix[1].argmax() == 1
    assert np.allclose(np.diag(matrix), own)
    assert own[2] == 0
    sampled, _ = METHODS[name](texts, titles, titles, step=2, **options)
    assert np.allclose(sampled, matrix[::2])


def test_threshold_allows_at_most_the_budget():
    scores = np.array([10, 50, 50, 90], dtype=float)
    for allowed in range(5):
        assert (scores > threshold_for(scores, allowed)).sum() <= allowed


def test_photos_sharing_a_book_stay_in_one_group():
    rows = [
        {"image_name": "a_1.jpg", "title": "X", "isbn": "1"},
        {"image_name": "a_2.jpg", "title": "Y", "isbn": "2"},
        {"image_name": "b.jpg", "title": "Y", "isbn": "2"},
        {"image_name": "c.jpg", "title": "Z", "isbn": "3"},
    ]
    groups = scene_groups(rows)
    assert groups["a_1.jpg"] == groups["a_2.jpg"] == groups["b.jpg"] != groups["c.jpg"]
