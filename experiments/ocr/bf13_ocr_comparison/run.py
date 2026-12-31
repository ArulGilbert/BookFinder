"""BF-13 step 2: run one engine on every crop and rotation, and save the raw lines.

Use the environment that has the engine:
    .venv-paddle:  python experiments/ocr/bf13_ocr_comparison/run.py paddle_small
    .venv-easyocr: python experiments/ocr/bf13_ocr_comparison/run.py easyocr
Interrupted runs continue where they stopped. Delete the predictions file to start again.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from experiments.ocr.bf13_ocr_comparison.engines import ENGINES  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Read all BF-13 crops with one OCR engine.")
    parser.add_argument("engine", choices=ENGINES)
    parser.add_argument("--limit", type=int, help="stop after this many crops, for a quick check")
    args = parser.parse_args()
    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    manifest = json.loads((HERE / "outputs" / "manifest.json").read_text(encoding="utf-8"))
    target = HERE / "outputs" / "predictions" / f"{args.engine}.jsonl"
    target.parent.mkdir(exist_ok=True)
    done = set()
    if target.exists():
        done = {json.loads(line)["name"] for line in target.read_text(encoding="utf-8").splitlines()}

    read = ENGINES[args.engine]()
    read(np.full((200, 200, 3), 255, np.uint8))  # warm-up, not timed
    with target.open("a", encoding="utf-8") as handle:
        for item in [m for m in manifest if m["name"] not in done][: args.limit]:
            image = Image.open(HERE / "outputs" / "crops" / f"{item['name']}.png")
            readings = {}
            for angle in cfg["rotations"]:
                pixels = np.array(image.rotate(angle, expand=True))
                start = time.perf_counter()
                lines = read(pixels)
                readings[angle] = {"lines": lines, "seconds": round(time.perf_counter() - start, 4)}
            handle.write(json.dumps({"name": item["name"], "readings": readings}, ensure_ascii=False) + "\n")
            handle.flush()
    print(f"{args.engine}: finished, saved to {target}")


if __name__ == "__main__":
    main()
