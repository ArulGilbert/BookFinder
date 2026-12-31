"""BF-13 step 3: compare the engines on identical crops.

    .venv-core: python experiments/ocr/bf13_ocr_comparison/score.py
"""

import csv
import json
import random
import sys
from pathlib import Path

import numpy as np
import yaml
from rapidfuzz import fuzz, process

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.text import main_title, normalize  # noqa: E402
from experiments.matching.bf17_fuzzy_matching.methods import METHODS  # noqa: E402

Readings = dict[str, dict]


def confident_text(reading: dict, minimum: float) -> str:
    return normalize(" ".join(text for text, score in reading["lines"] if score >= minimum))


def weight(reading: dict, minimum: float) -> float:
    """How much was read, and how surely. Used to pick a rotation without knowing the answer."""
    return sum(score * len(normalize(text)) for text, score in reading["lines"] if score >= minimum)


def combine(readings: Readings, how: str, minimum: float) -> str:
    if how == "upright only":
        return confident_text(readings["0"], minimum)
    if how == "best rotation":
        return confident_text(max(readings.values(), key=lambda r: weight(r, minimum)), minimum)
    return " ".join(confident_text(r, minimum) for r in readings.values()).strip()


def words_read(title: str, text: str, cutoff: float) -> float:
    words, seen = normalize(title).split(), text.split()
    if not seen:
        return 0.0
    return float((process.cdist(words, seen, scorer=fuzz.ratio).max(axis=1) >= cutoff).mean())


def interval(values: np.ndarray, seed: int) -> list[float]:
    """95% bootstrap interval of the mean."""
    draws = np.random.default_rng(seed).choice(values, (2000, len(values)))
    return [round(float(x), 3) for x in np.percentile(draws.mean(axis=1), [2.5, 97.5])]


def main() -> None:
    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    manifest = json.loads((HERE / "outputs" / "manifest.json").read_text(encoding="utf-8"))
    with (ROOT / cfg["identify_titles"]).open(encoding="utf-8-sig", newline="") as handle:
        others = {normalize(main_title(r["title"])) for r in csv.DictReader(handle)}
    own = {normalize(main_title(m["title"])) for m in manifest}
    others = sorted(others - own - {"", "nil"})
    pool = sorted(own) + random.Random(cfg["seed"]).sample(others, min(cfg["identify_pool"], len(others)))
    position = {t: i for i, t in enumerate(pool)}

    lengths = np.array([len(t) for t in pool])

    results: dict = {}
    details: dict = {}
    for path in sorted((HERE / "outputs" / "predictions").glob("*.jsonl")):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        read = {r["name"]: r["readings"] for r in rows}
        if missing := [m["name"] for m in manifest if m["name"] not in read]:
            print(f"Skipping {path.stem}: {len(missing)} crops not read yet")
            continue
        for how in ("upright only", "best rotation", "all rotations"):
            for split in ("dev", "test"):
                items = [m for m in manifest if m["split"] == split]
                texts = [combine(read[m["name"]], how, cfg["min_line_confidence"]) for m in items]
                pairs = list(zip(items, texts, strict=True))
                share = np.array([words_read(m["title"], t, cfg["word_cutoff"]) for m, t in pairs])
                scores, _ = METHODS["blend"](texts, pool, texts)  # best matcher from BF-17
                truth = np.array([position[normalize(main_title(m["title"]))] for m in items])
                true_scores = scores[np.arange(len(items)), truth]
                # A short title inside a longer one ties with it, so the longer title wins a tie.
                tied = (scores == true_scores[:, None]) & (lengths[None, :] >= lengths[truth][:, None])
                rank = ((scores > true_scores[:, None]) | tied).sum(axis=1)
                found = (rank == 1) & (true_scores > 0)
                source = np.array([m["source"] for m in items])
                names = [str(n) for n in np.unique(source)]
                angles = cfg["rotations"] if how != "upright only" else [0]
                seconds = [sum(read[m["name"]][str(a)]["seconds"] for a in angles) for m in items]
                results[f"{path.stem} | {how} | {split}"] = {
                    "title_words_read": round(float(share.mean()), 3),
                    "title_words_read_95": interval(share, cfg["seed"]),
                    "identified": round(float(found.mean()), 3),
                    "identified_95": interval(found.astype(float), cfg["seed"]),
                    "identified_top5": round(float(((rank <= 5) & (true_scores > 0)).mean()), 3),
                    "by_source": {n: round(float(found[source == n].mean()), 3) for n in names},
                    "nothing_read": round(float(np.mean([not t for t in texts])), 3),
                    "seconds_median_p95": [round(float(np.percentile(seconds, q)), 2) for q in (50, 95)],
                }
                details[f"{path.stem} | {how} | {split}"] = {
                    m["name"]: [m["title"], t, bool(f), float(w)]
                    for m, t, f, w in zip(items, texts, found, share, strict=True)
                }
    out = HERE / "outputs" / "scores.json"
    out.write_text(json.dumps({"config": cfg, "results": results}, indent=1), encoding="utf-8")
    (HERE / "outputs" / "details.json").write_text(
        json.dumps(details, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    for name, r in results.items():
        print(
            f"{name:44} words {r['title_words_read']:.2f} {r['title_words_read_95']}  "
            f"id {r['identified']:.2f} {r['identified_95']} top5 {r['identified_top5']:.2f}  "
            f"{r['by_source']}  empty {r['nothing_read']:.2f}  s {r['seconds_median_p95']}"
        )


if __name__ == "__main__":
    main()
