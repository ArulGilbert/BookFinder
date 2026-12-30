"""BF-02: tune classical spine detectors on dev, then score them once on test.

Run from the repository root:
    python experiments/detection/bf02_opencv_baseline/run.py
"""

import argparse
import itertools
import json
import logging
import platform
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.detection import DetectionTotals, polygon_iou  # noqa: E402
from experiments.detection.bf02_opencv_baseline.methods import METHODS, Params  # noqa: E402

log = logging.getLogger("bf02")
Job = tuple[str, list[np.ndarray], str, dict]


def load_truth(root: Path, wanted: set[str]) -> dict[str, list[np.ndarray]]:
    truth: dict[str, list[np.ndarray]] = {}
    for part in ("train", "valid", "test"):
        coco = json.loads((root / part / "_annotations.coco.json").read_text(encoding="utf-8"))
        names = {i["id"]: f"{part}/{i['file_name']}" for i in coco["images"]}
        truth |= {n: [] for n in names.values() if n in wanted}
        for a in coco["annotations"]:
            name = names[a["image_id"]]
            if name in wanted and min(a["bbox"][2:]) >= 2 and len(a["segmentation"][0]) >= 6:
                truth[name].append(np.array(a["segmentation"][0], dtype=float).reshape(-1, 2))
    if missing := wanted - truth.keys():
        raise FileNotFoundError(f"{len(missing)} split images have no annotations, e.g. {sorted(missing)[0]}")
    return truth


def run_one(job: Job) -> tuple[np.ndarray, np.ndarray, float]:
    path, truth, method, params = job
    cv2.setNumThreads(1)
    image = cv2.imread(path)
    if image is None:
        raise OSError(f"Cannot read {path}")
    start = time.perf_counter()
    quads = METHODS[method](image, Params(**params))
    seconds = time.perf_counter() - start
    return quads, polygon_iou(list(quads), truth, *image.shape[:2]), seconds


def score(ious: list[np.ndarray], threshold: float) -> dict:
    totals = DetectionTotals()
    for iou in ious:
        totals.add(iou, threshold)
    return totals.summary()


def thickness_group(polygon: np.ndarray) -> str:
    short = min(cv2.minAreaRect(polygon.astype(np.float32))[1])
    return "under 15 px" if short < 15 else "15-30 px" if short < 30 else "30 px or more"


def recall_by_thickness(truth: list[list[np.ndarray]], ious: list[np.ndarray], threshold: float) -> dict:
    found, total = defaultdict(int), defaultdict(int)
    for polygons, iou in zip(truth, ious, strict=True):
        one = DetectionTotals()
        hit = {t for _, t in one.add(iou, threshold)}
        for k, polygon in enumerate(polygons):
            total[thickness_group(polygon)] += 1
            found[thickness_group(polygon)] += k in hit
    return {g: {"books": total[g], "recall": round(found[g] / total[g], 4)} for g in sorted(total)}


def draw(path: str, quads: np.ndarray, truth: list[np.ndarray], target: Path) -> None:
    image = cv2.imread(path)
    cv2.polylines(image, [t.astype(int) for t in truth], True, (0, 200, 0), 1)
    cv2.polylines(image, [q.astype(int) for q in quads], True, (0, 0, 255), 2)
    cv2.imwrite(str(target), image)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Tune on dev, then score once on test.")
    parser.add_argument("--methods", nargs="+", choices=METHODS, default=list(METHODS))
    wanted = parser.parse_args().methods
    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    root = ROOT / cfg["data_root"]
    splits = json.loads((ROOT / cfg["split_file"]).read_text(encoding="utf-8"))["splits"]
    truth = load_truth(root, set(splits["dev"]) | set(splits["test"]))
    out = HERE / "outputs" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)

    def jobs(split: str, method: str, params: dict) -> list[Job]:
        return [(str(root / n), truth[n], method, params) for n in splits[split]]

    results: dict = {}
    with ProcessPoolExecutor(cfg["workers"]) as pool:
        for method in wanted:
            grid = cfg["grid"][method]
            trials = [dict(zip(grid, values, strict=True)) for values in itertools.product(*grid.values())]
            size = len(splits["dev"])
            flat = [j for t in trials for j in jobs("dev", method, t)]
            ious = [r[1] for r in pool.map(run_one, flat, chunksize=16)]
            scored = [score(ious[k * size : (k + 1) * size], cfg["tune_iou"]) for k in range(len(trials))]
            best = max(range(len(trials)), key=lambda k: scored[k]["f1"])

            outcome = list(pool.map(run_one, jobs("test", method, trials[best]), chunksize=8))
            test_truth = [truth[n] for n in splits["test"]]
            test_ious = [r[1] for r in outcome]
            ms = [r[2] * 1000 for r in outcome]
            results[method] = {
                "params": trials[best],
                "trials": len(trials),
                "dev": scored[best],
                "test": {f"iou_{t}": score(test_ious, t) for t in cfg["iou_thresholds"]},
                "test_recall_by_thickness": recall_by_thickness(test_truth, test_ious, cfg["tune_iou"]),
                "ms_per_image_median_p95": [round(float(np.percentile(ms, q)), 1) for q in (50, 95)],
            }
            log.info("%s %s", method, json.dumps(results[method]))
            (out / method).mkdir()
            for name, (quads, *_), polygons in zip(splits["test"], outcome, test_truth, strict=True):
                draw(str(root / name), quads, polygons, out / method / Path(name).name)

    environment = {"python": sys.version.split()[0], "opencv": cv2.__version__, "cpu": platform.processor()}
    record = {"config": cfg, "environment": environment, "results": results}
    (out / "metrics.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    log.info("Saved to %s", out)


if __name__ == "__main__":
    main()
