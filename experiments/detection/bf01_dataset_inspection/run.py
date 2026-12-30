"""BF-01: inspect the downloaded datasets and freeze a scene-grouped split.

Run from the repository root:
    python experiments/detection/bf01_dataset_inspection/run.py
"""

import csv
import hashlib
import io
import json
import logging
import re
import sys
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from benchmarks.splits import group_split  # noqa: E402

log = logging.getLogger("bf01")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def describe(name: str, data: bytes) -> dict:
    """Size, real format, EXIF facts and hashes of one image."""
    with Image.open(io.BytesIO(data)) as image:
        size, fmt, exif = image.size, image.format, image.getexif()
        image.draft("L", (256, 256))
        tiny = np.asarray(image.convert("L").resize((9, 8), Image.Resampling.BILINEAR), dtype=int)
    bits = (tiny[:, 1:] > tiny[:, :-1]).flatten()
    return {
        "name": name,
        "size": size,
        "format": fmt,
        "gps": bool(exif.get_ifd(0x8825)),
        "sha": hashlib.sha256(data).hexdigest(),
        "dhash": bits,
    }


def summarize(images: list[dict], small: int, near_bits: int) -> dict:
    long_side = [max(i["size"]) for i in images]
    hashes = np.array([i["dhash"] for i in images])
    distance = (hashes[:, None] != hashes[None]).sum(-1)
    pairs = np.argwhere(np.triu(distance <= near_bits, 1))
    return {
        "images": len(images),
        "real_formats": dict(Counter(i["format"] for i in images)),
        "long_side_min_median_max": [min(long_side), int(np.median(long_side)), max(long_side)],
        f"long_side_below_{small}": sum(v < small for v in long_side),
        "exact_duplicates": len(images) - len({i["sha"] for i in images}),
        "near_duplicate_pairs": len(pairs),
        "near_duplicate_examples": [[images[a]["name"], images[b]["name"]] for a, b in pairs[:5]],
        "images_with_gps": sum(i["gps"] for i in images),
    }


def describe_all(items: Iterable[tuple[str, bytes]]) -> list[dict]:
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda item: describe(*item), items))


def inspect_library(cfg: dict, small: int, near: int) -> dict:
    with zipfile.ZipFile(ROOT / cfg["images"]) as archive:
        names = sorted(n for n in archive.namelist() if n.lower().endswith(".jpg"))
        others = [n for n in archive.namelist() if n not in names]
        result = summarize(describe_all((n, archive.read(n)) for n in names), small, near)
    rows = read_csv(ROOT / cfg["annotations"])
    seen: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        seen[row["image_name"], row["mask_id"]].append(row)
    repeated = [v for v in seen.values() if len(v) > 1]
    stems = {Path(n).stem for n in names}
    split_names = {r["image_name"] for r in rows}
    return result | {
        "non_image_files_in_archive": others,
        "annotation_rows": len(rows),
        "split_images_referenced": len(split_names),
        "split_images_without_original": sum(
            re.sub(r"_\d+$", "", Path(n).stem) not in stems for n in split_names
        ),
        "repeated_image_mask_keys": len(repeated),
        "repeated_keys_with_different_title": sum(len({r["title"] for r in v}) > 1 for v in repeated),
        "repeated_keys_fully_identical": sum(len({tuple(r.values()) for r in v}) == 1 for v in repeated),
        "rows_with_title": sum(bool(r["title"].strip()) for r in rows),
    }


def inspect_shelfaura(cfg: dict, small: int, near: int) -> dict:
    root = ROOT / cfg["root"]
    files = sorted((root / "shelf_images").iterdir())
    images = describe_all((f.name, f.read_bytes()) for f in files)
    size_of = {i["name"]: max(i["size"]) for i in images}
    books = read_csv(root / "book_metadata_master.csv")
    usable = [b for b in books if size_of.get(b["crop_filename"].split("_book_")[0] + ".jpg", 0) >= small]
    return summarize(images, small, near) | {
        "books_listed_on_shelves": len(read_csv(root / "shelf_metadata_master.csv")),
        "books_with_crop_and_text": len(books),
        "crops_from_large_enough_photos": len(usable),
        "box_or_polygon_files": 0,
    }


def source_name(file_name: str) -> str:
    """Name of the original photo; Roboflow adds a suffix for each augmented copy."""
    return file_name.split(".rf.")[0]


def scene_name(source: str) -> str:
    """Coarse scene: one video, or one camera and day. Errs towards merging."""
    if m := re.match(r"(.+_(?:mov|mp4))-\d+", source):
        return m[1]
    if m := re.match(r"(PXL|IMG)_(\d{8})", source):
        return f"{m[1]}_{m[2]}"
    if re.match(r"IMG_\d+_", source):
        return "IMG_numbered"
    if m := re.match(r"(\d{8})_\d{6}", source):
        return m[1]
    if re.match(r"\d+(-\d+-)?_", source):
        return "numbered"
    return source


def inspect_open_shelves(cfg: dict, small: int, near: int) -> tuple[dict, dict[str, str]]:
    root = ROOT / cfg["root"]
    published: dict[str, set[str]] = defaultdict(set)
    sources: dict[str, str] = {}
    counts: Counter = Counter()
    copies = []
    for part in ("train", "valid", "test"):
        coco = json.loads((root / part / "_annotations.coco.json").read_text(encoding="utf-8"))
        counts["polygons"] += len(coco["annotations"])
        counts["degenerate"] += sum(a["bbox"][2] < 2 or a["bbox"][3] < 2 for a in coco["annotations"])
        for image in sorted(coco["images"], key=lambda i: i["file_name"]):
            source = source_name(image["file_name"])
            published[scene_name(source)].add(part)
            copies.append(f"{part}/{image['file_name']}")
            sources.setdefault(source, copies[-1])
    images = describe_all((c, (root / c).read_bytes()) for c in copies)
    report = summarize(images, small, near) | {
        "source_photos": len(sources),
        "scenes": len(published),
        "scenes_in_more_than_one_published_split": sorted(s for s, v in published.items() if len(v) > 1),
        **counts,
    }
    return report, sources


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cfg = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    small, near = cfg["small_image_pixels"], cfg["near_duplicate_bits"]

    open_shelves, sources = inspect_open_shelves(cfg["open_shelves"], small, near)
    split = group_split({s: scene_name(s) for s in sources}, cfg["test_fraction"], cfg["seed"])
    report = {
        "library": inspect_library(cfg["library"], small, near),
        "shelfaura": inspect_shelfaura(cfg["shelfaura"], small, near),
        "open_shelves": open_shelves | {"new_split_sizes": {k: len(v) for k, v in split.items()}},
    }
    split_path = ROOT / cfg["split_file"]
    payload = {
        "dataset": "Open Shelves v8, Zenodo 10885753",
        "rule": "one copy per source photo, grouped by scene",
        "seed": cfg["seed"],
        "splits": {name: [sources[s] for s in items] for name, items in split.items()},
    }
    text = json.dumps(payload, indent=1) + "\n"
    if split_path.exists() and split_path.read_text(encoding="utf-8") != text:
        raise SystemExit(f"{split_path} is frozen and would change. Use a new version name instead.")
    split_path.write_text(text, encoding="utf-8", newline="\n")

    out = HERE / "outputs"
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log.info("%s", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
