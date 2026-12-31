"""BF-17: match noisy spine text to wishlist titles. Thresholds come from dev and are scored on test.

Run from the repository root:
    python experiments/matching/bf17_fuzzy_matching/run.py
"""

import argparse
import csv
import json
import logging
import random
import re
import sys
import time
from collections import defaultdict
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import numpy as np
import rapidfuzz
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.splits import group_split  # noqa: E402
from benchmarks.text import main_title, normalize  # noqa: E402
from experiments.matching.bf17_fuzzy_matching.methods import METHODS, word_weights  # noqa: E402

log = logging.getLogger("bf17")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def usable(row: dict[str, str]) -> bool:
    return not any(row[k] == "True" for k in ("not_book", "not_in_db", "segmentation_merged_books"))


def scene_groups(rows: list[dict[str, str]]) -> dict[str, str]:
    """Map each photo to a group. Halves of one photo, and photos sharing a book, stay together."""
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            x = parent[x]
        return x

    owner: dict[str, str] = {}
    for row in rows:
        original = re.sub(r"(_\d)?\.jpg$", "", row["image_name"])
        parent[find(row["image_name"])] = find(original)
        book = normalize(row["title"]) + row["isbn"]
        parent[find(original)] = find(owner.setdefault(book, original))
    return {row["image_name"]: find(row["image_name"]) for row in rows}


def threshold_for(false_scores: np.ndarray, allowed: float) -> float:
    """The lowest threshold that lets at most `allowed` of these false pairs through (score > threshold)."""
    keep = int(allowed)
    if keep >= len(false_scores):
        return -1.0
    return float(np.partition(false_scores, len(false_scores) - keep - 1)[len(false_scores) - keep - 1])


FORMS: dict[str, tuple[Callable[[str], str], ...]] = {
    "full_title": (str.strip,),
    "main_title": (main_title,),
    "either": (main_title, str.strip),  # the better of the two scores
}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Set thresholds on dev, then score once on test.")
    parser.add_argument("--forms", nargs="+", choices=FORMS, default=list(FORMS))
    parser.add_argument("--methods", nargs="+", choices=METHODS, default=list(METHODS))
    args = parser.parse_args()
    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    rows = [r for r in read_csv(ROOT / cfg["annotations"]) if usable(r)]
    split = group_split(scene_groups(rows), cfg["test_fraction"], cfg["seed"])
    catalogue = sorted({r["title"].strip() for r in read_csv(ROOT / cfg["catalogue"])})
    wishlist = random.Random(cfg["seed"]).sample(catalogue, cfg["distractors"])
    options = {"word_cutoff": cfg["word_cutoff"], "workers": cfg["workers"], "step": cfg["false_step"]}
    options["weights"] = word_weights([normalize(t) for t in catalogue])
    photo_rows: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        photo_rows[row["image_name"]].append(row)

    results: dict = {}
    misses: dict[str, list] = {}
    for form in args.forms:
        entry_heads = np.array([normalize(main_title(t)) for t in wishlist])
        for name in args.methods:
            data = {}
            for part in ("dev", "test"):
                spines = [r for photo in split[part] for r in photo_rows[photo]]
                texts = [normalize(r["ocr"]) for r in spines]
                sampled = spines[:: cfg["false_step"]]
                own_heads = np.array([normalize(main_title(r["title"])) for r in sampled])
                start = time.perf_counter()
                scores, true = None, None
                for shorten in FORMS[form]:
                    entries = [normalize(shorten(t)) for t in wishlist]
                    own = [normalize(shorten(r["title"])) for r in spines]
                    some, some_true = METHODS[name](texts, entries, own, **options)
                    scores = some if scores is None else np.maximum(scores, some)
                    true = some_true if true is None else np.maximum(true, some_true)
                seconds = time.perf_counter() - start
                # Another edition or volume with the same main title is not a false alert.
                false = scores[own_heads[:, None] != entry_heads[None, :]]
                data[part] = (true, false, len(split[part]), seconds, spines)
            outcome = {"seconds_test": round(data["test"][3], 2)}
            scale = cfg["wishlist_size"] / len(wishlist) * cfg["false_step"]
            for budget in cfg["false_alerts_per_photo"]:
                threshold = threshold_for(data["dev"][1], budget * data["dev"][2] / scale)
                true, false, photos, _, spines = data["test"]
                alerts = float((false > threshold).sum() * scale / photos)
                outcome[f"budget_{budget}"] = {
                    "threshold": round(threshold, 1),
                    "dev_recall": round(float((data["dev"][0] > threshold).mean()), 4),
                    "test_recall": round(float((true > threshold).mean()), 4),
                    "test_false_alerts_per_photo": round(alerts, 3),
                }
                misses[f"{form}/{name}/{budget}"] = [
                    [r["title"].strip(), r["ocr"], round(float(s), 1)]
                    for r, s in zip(spines, true, strict=True)
                    if s <= threshold
                ]
            results[f"{form}/{name}"] = outcome
            log.info("%-28s %s", f"{form}/{name}", json.dumps(outcome))

    out = HERE / "outputs" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    counts = {
        part: {"photos": len(names), "spines": sum(len(photo_rows[n]) for n in names)}
        for part, names in split.items()
    }
    record = {"config": cfg, "rapidfuzz": rapidfuzz.__version__, "counts": counts, "results": results}
    (out / "metrics.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    (out / "misses.json").write_text(json.dumps(misses, indent=1, ensure_ascii=False), encoding="utf-8")
    log.info("%s\nSaved to %s", json.dumps(counts), out)


if __name__ == "__main__":
    main()
