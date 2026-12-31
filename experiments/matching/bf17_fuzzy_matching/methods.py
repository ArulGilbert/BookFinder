"""Title matchers. Scores run from 0 to 100.

Each matcher compares every `step`-th OCR text with every wishlist title, and also returns the score
of each text against its own true title (`own[i]` belongs to `texts[i]`).
"""

from collections import Counter
from collections.abc import Callable, Sequence

import numpy as np
from rapidfuzz import fuzz, process

Scores = tuple[np.ndarray, np.ndarray]
WordWeights = dict[str, float]


def word_weights(corpus: Sequence[str]) -> WordWeights:
    """Rare and long words say more about a book. Unknown words get the highest rarity."""
    counts = Counter(w for t in corpus for w in set(t.split()))
    counts[""] = 1
    return {w: float(np.log(1 + len(corpus) / n)) for w, n in counts.items()}


def exact(
    texts: Sequence[str], titles: Sequence[str], own: Sequence[str], *, step: int = 1, **_: object
) -> Scores:
    """100 when the whole title appears in the text as complete words."""
    padded, texts = [f" {t} " for t in titles], [f" {t} " for t in texts]
    matrix = np.array([[100.0 * (t in text) for t in padded] for text in texts[::step]], dtype=np.float32)
    diagonal = [100.0 * (f" {t} " in x) for t, x in zip(own, texts, strict=True)]
    return matrix, np.array(diagonal, dtype=np.float32)


def _rapidfuzz(scorer: Callable) -> Callable[..., Scores]:
    def score(
        texts: Sequence[str],
        titles: Sequence[str],
        own: Sequence[str],
        *,
        step: int = 1,
        workers: int = 1,
        **_: object,
    ) -> Scores:
        options = {"scorer": scorer, "workers": workers, "dtype": np.float32}
        return process.cdist(texts[::step], titles, **options), process.cpdist(texts, own, **options)

    return score


partial_ratio = _rapidfuzz(fuzz.partial_ratio)
token_set_ratio = _rapidfuzz(fuzz.token_set_ratio)


def word_coverage(
    texts: Sequence[str],
    titles: Sequence[str],
    own: Sequence[str],
    *,
    weights: WordWeights,
    word_cutoff: float = 75,
    step: int = 1,
    workers: int = 1,
    **_: object,
) -> Scores:
    """Weighted share of the title's words that appear, roughly spelled, in the text."""
    seen = sorted({w for t in texts for w in t.split()})
    vocabulary = sorted({w for t in [*titles, *own] for w in t.split()})
    column, row = {w: i for i, w in enumerate(vocabulary)}, {w: i for i, w in enumerate(seen)}
    if not seen or not vocabulary:
        return np.zeros((len(texts[::step]), len(titles)), np.float32), np.zeros(len(texts), np.float32)
    similar = process.cdist(
        seen, vocabulary, scorer=fuzz.ratio, score_cutoff=word_cutoff, workers=workers, dtype=np.uint8
    )

    def parts(title: str) -> tuple[list[int], np.ndarray]:
        words = title.split()
        w = np.array([weights.get(x, weights[""]) * min(len(x), 6) for x in words], np.float32)
        return [column[x] for x in words], w / max(float(w.sum()), 1e-6)

    title_parts = [parts(t) for t in titles]
    matrix = np.zeros((len(texts[::step]), len(titles)), np.float32)
    diagonal = np.zeros(len(texts), np.float32)
    for i, text in enumerate(texts):
        if words := [row[w] for w in set(text.split())]:
            best = similar[words].max(axis=0).astype(np.float32)
            if i % step == 0:
                matrix[i // step] = [best[columns] @ w for columns, w in title_parts]
            columns, w = parts(own[i])
            diagonal[i] = best[columns] @ w
    return matrix, diagonal


def blend(texts: Sequence[str], titles: Sequence[str], own: Sequence[str], **options: object) -> Scores:
    """Plain average of two matchers that fail in different ways."""
    a, b = (m(texts, titles, own, **options) for m in (partial_ratio, token_set_ratio))
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2


METHODS: dict[str, Callable[..., Scores]] = {
    "exact": exact,
    "ratio": _rapidfuzz(fuzz.ratio),
    "partial_ratio": partial_ratio,
    "token_set_ratio": token_set_ratio,
    "WRatio": _rapidfuzz(fuzz.WRatio),
    "word_coverage": word_coverage,
    "blend": blend,
}
