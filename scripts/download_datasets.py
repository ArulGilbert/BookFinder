"""Download the research datasets into datasets/ and verify their checksums.

Uses only the standard library:
    python scripts/download_datasets.py open-shelves shelfaura library-dataset book-spine-ocr

Read docs/DATASETS_AND_LICENSES.md first. These files must not be committed or redistributed.
"""

import argparse
import hashlib
import shutil
import urllib.request
import zipfile
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "datasets"
LIBRARY_RAW = "https://raw.githubusercontent.com/llabres/library-dataset/HEAD/"
LIBRARY_IMAGES = (
    "https://cvcuab-my.sharepoint.com/:u:/g/personal/allabres_cvc_uab_cat/"
    "EeLjfNfMHItDps97t7xZ7UgBW-xBnuewRbHGEUmGsMpEFg?e=Fnn2Eq&download=1"
)
SPINE_OCR = (
    "https://huggingface.co/datasets/quist99/book-spine-ocr/resolve/2721a93cd51e1e9319057a8c0b35c0db28cdfcac/full/"
)
# dataset -> (file name, URL, SHA-256, extract)
DATASETS: dict[str, list[tuple[str, str, str, bool]]] = {
    "open-shelves": [
        (
            "open-shelves-v8-coco-seg.zip",
            "https://zenodo.org/api/records/10885753/files/Open%20Shelves.v8i.coco-segmentation.zip/content",
            "78a8a144bb2ecd74a7b93064469068bd944beaef5256ba2baf6724a77af2596a",
            True,
        )
    ],
    "shelfaura": [
        (
            "ShelfAura-Dataset-v1.zip",
            "https://zenodo.org/api/records/19135523/files/ShelfAura-Dataset-v1.zip/content",
            "e907454f22a46abaeb8736a9eae0460a377dfc212a1b02c778b294555327a632",
            True,
        )
    ],
    "book-spine-ocr": [
        (
            "validation.parquet",
            SPINE_OCR + "validation-00000-of-00001.parquet",
            "877ca026dcda666ffa944ac44b3ae1ea5fd2337a8c79ce74ca037c7538683a85",
            False,
        ),
        (
            "test.parquet",
            SPINE_OCR + "test-00000-of-00001.parquet",
            "da73364c4782dba81045ca5f2713742de6c2c46fb109b498b5983c90b866935b",
            False,
        ),
    ],
    "library-dataset": [
        (
            "original_images_library.zip",
            LIBRARY_IMAGES,
            "263125f5b25f686937fa99feb44abd892388cd712762f88c9d8328a1d9667469",
            False,
        ),
        (
            "library_books_annotations.csv",
            LIBRARY_RAW + "data/annotations/library_books_annotations.csv",
            "2aa291e412954f22c66f7c65a3315d99b9ee9cd19dbd2df7b67d1a85f397dae3",
            False,
        ),
        (
            "library_books.csv",
            LIBRARY_RAW + "data/target_lists/library_books.csv",
            "fb1e62a7aee533d896898d0801c4d5a4a4b62cb147bc567d9e2b7a8f44be488e",
            False,
        ),
    ],
}


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def fetch(url: str, target: Path) -> None:
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    partial = target.with_suffix(target.suffix + ".part")
    with opener.open(request, timeout=60) as response, partial.open("wb") as handle:
        shutil.copyfileobj(response, handle, 1 << 20)
    partial.replace(target)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and verify research datasets.")
    parser.add_argument("names", nargs="+", choices=DATASETS)
    for name in parser.parse_args().names:
        folder = ROOT / name
        folder.mkdir(parents=True, exist_ok=True)
        for file_name, url, expected, extract in DATASETS[name]:
            target = folder / file_name
            if not target.exists():
                print(f"Downloading {name}/{file_name}")
                fetch(url, target)
            if (actual := sha256(target)) != expected:
                raise SystemExit(f"Checksum mismatch for {target}: {actual}. The source may have changed.")
            if extract:
                with zipfile.ZipFile(target) as archive:
                    archive.extractall(folder)
            print(f"OK {name}/{file_name}")


if __name__ == "__main__":
    main()
