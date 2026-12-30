# BF-01 — Dataset inspection

- **Status:** Evaluated for three datasets
- **Date:** 2026-12-30
- **Reproduce:** `.\.venv-core\Scripts\python.exe experiments\detection\bf01_dataset_inspection\run.py` (about 5 seconds)
- **Hypothesis:** public data covers OCR and matching, but not spine localization for English shelves.

## Results

| | Library Dataset | ShelfAura | Open Shelves v8 |
| --- | --- | --- | --- |
| Images | 285 | 111 | 482, from 149 source photos |
| Longest side, min / median / max | 2737 / 4624 / 4624 | 225 / 960 / 5712 | 640, all stretched to a square |
| Book outlines | None | None | 9,678 polygons |
| Text | Commercial OCR output | Transcriptions for 1,754 crops | None |
| Main language | Spanish, Catalan | English | English |

### Library Dataset

- Sharp, realistic photos of one library. The archive holds only images: **the SAM masks described in the paper are not in it.**
- 44 image and mask pairs appear twice: 4 are identical rows and 4 disagree on the title.
- 5 of the 406 split-image names have no matching original by file name.

### ShelfAura

- **The license claim is doubtful.** It is published as CC BY 4.0, but at least one photo (`BookShelf_039`) has an Alamy stock-photo watermark. 24 files are WebP and 4 are AVIF, all renamed to `.jpg`, and only 6 have a camera model. Many images were probably collected from the web.
- 58 of 111 photos are under 1000 pixels on the longest side; 1,172 of 1,754 crops come from larger ones.
- Shelf lists name 2,319 books, but only 1,754 have crops. The README says some titles were OCR-assisted and may contain errors.

### Open Shelves

- Good polygon quality in the samples viewed.
- **The published splits leak.** 8 of 32 scenes appear in more than one split, including frames of the same video.
- Stretching to 640 × 640 distorts proportions and makes most text too small for OCR tests. Some images have rotated copies with black corners.
- Three sources give three licenses: CC BY-NC-SA 4.0 (GitHub), CC BY-NC 4.0 (Zenodo) and CC BY 4.0 (inside the download). We follow the strictest.

## Conclusion

The hypothesis was partly wrong: Open Shelves does provide outlines for mostly English books, but its license rules out shipping models trained on it.

| Use | Dataset |
| --- | --- |
| Detection baseline, local evaluation only | Open Shelves, with our own split |
| OCR ground truth, local evaluation only | ShelfAura, larger photos |
| Matching and OCR stress test, local only | Library Dataset |
| Training a model we can release | **None yet** |

The frozen split is `datasets/annotations/open_shelves_split_v1.json`: 75 dev and 74 test photos, one copy per source photo, with no scene shared.

## Next action

Find or create data that can be used to train a releasable detector (OQ-5).
