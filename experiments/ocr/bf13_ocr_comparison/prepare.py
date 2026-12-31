"""BF-13 step 1: pick the spine crops and save them, upright and resized, with a manifest.

    .venv-core: python experiments/ocr/bf13_ocr_comparison/prepare.py
"""

import csv
import io
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import pyarrow.parquet as pq
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.splits import group_split  # noqa: E402
from benchmarks.text import normalize  # noqa: E402

Item = tuple[str, str, str, Image.Image]


def shelfaura(cfg: dict, rng: random.Random) -> dict[str, list[Item]]:
    """Crops split by shelf photo, taking few per photo so that no shelf dominates."""
    root = ROOT / cfg["shelfaura"]
    photos = (root / "shelf_images").iterdir()
    large = {p.stem for p in photos if max(Image.open(p).size) >= cfg["min_photo_side"]}
    by_photo: dict[str, list[dict]] = defaultdict(list)
    with (root / "book_metadata_master.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            photo = row["crop_filename"].split("_book_")[0]
            if photo in large and normalize(row["title"]) not in ("", "nil"):
                by_photo[photo].append(row)
    split = group_split({p: p for p in by_photo}, 0.7, cfg["seed"])
    picked: dict[str, list[Item]] = {}
    for part, photos in split.items():
        for photo in photos:
            rng.shuffle(by_photo[photo])
        depth = max(len(by_photo[p]) for p in photos)
        order = [by_photo[p][k] for k in range(depth) for p in photos if k < len(by_photo[p])]
        picked[part] = [
            (
                row["crop_filename"].removesuffix(".png"),
                row["title"],
                "" if row["author"] == "nil" else row["author"],
                Image.open(root / "crop_book_images" / row["crop_filename"]),
            )
            for row in order[: cfg["samples"][part]]
        ]
    return picked


def spine_ocr(cfg: dict, rng: random.Random) -> dict[str, list[Item]]:
    """Published validation rows are our dev, test rows our test. A "~" marks text that is cut off."""
    picked: dict[str, list[Item]] = {}
    for part, name in (("dev", "validation"), ("test", "test")):
        rows = pq.read_table(ROOT / cfg["spine_ocr"] / f"{name}.parquet").to_pylist()
        labels = [json.loads(r["completion"]) for r in rows]
        titles = [x.get("title") or "" for x in labels]
        usable = [i for i, t in enumerate(titles) if normalize(t) and "~" not in t]
        picked[part] = [
            (
                f"{name}_{i:04d}",
                labels[i]["title"],
                labels[i].get("author") or "",
                Image.open(io.BytesIO(rows[i]["image"]["bytes"])),
            )
            for i in rng.sample(usable, cfg["samples"][part])
        ]
    return picked


def upright(image: Image.Image, long_side: tuple[int, int]) -> Image.Image:
    image = image.convert("RGB")
    if image.width > image.height:
        image = image.rotate(90, expand=True)
    target = min(max(image.height, long_side[0]), long_side[1])
    width = max(8, round(image.width * target / image.height))
    return image.resize((width, target), Image.Resampling.LANCZOS)


def main() -> None:
    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    folder = HERE / "outputs" / "crops"
    folder.mkdir(parents=True, exist_ok=True)
    manifest = []
    for source, load in (("shelfaura", shelfaura), ("spine_ocr", spine_ocr)):
        for part, items in load(cfg, random.Random(cfg["seed"])).items():
            for name, title, author, image in items:
                upright(image, cfg["long_side"]).save(folder / f"{name}.png")
                manifest.append(
                    {
                        "name": name,
                        "source": source,
                        "split": part,
                        "title": title,
                        "author": author,
                        "original_width": min(image.size),
                    }
                )
    (HERE / "outputs" / "manifest.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    print(f"{len(manifest)} crops saved to {folder}")


if __name__ == "__main__":
    main()
