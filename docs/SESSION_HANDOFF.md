# Session handoff

**Updated:** 2026-12-31
**Status:** Phases 0 and 1 complete. Phase 3 (OCR and matching) in progress. Phase 2 (detection) waits for training data.

## Completed

- Repository structure, documentation, license register and experiment register.
- Five Python 3.12 environments, lock files, `setup.ps1` and setup instructions.
- Dataset download script with checksums.
- Shared split, detection-metric and text-normalization code in `benchmarks/`, with tests.
- BF-01, BF-02, BF-17 and an early look at BF-13.
- Developer review of candidate datasets, and a [data preparation guide](DATA_PREPARATION.md).

## Experiments run

| ID | Actual result |
| --- | --- |
| [BF-01](../experiments/detection/bf01_dataset_inspection/README.md) | Three datasets inspected. None can train a detector we can release. Published Open Shelves splits leak, so we use our own |
| [BF-02](../experiments/detection/bf02_opencv_baseline/README.md) | Best classical method: recall 0.36, precision 0.53 on 74 test photos at IoU 0.5 |
| [BF-13](../experiments/ocr/bf13_ocr_comparison/README.md) | On 150 ready-cut spines, PaddleOCR small identifies 0.88 of titles, tiny 0.79, EasyOCR 0.61, Tesseract 0.47 |
| [BF-17](../experiments/matching/bf17_fuzzy_matching/README.md) | Best title matcher: recall 0.93 at about 1 false alert per photo and 0.83 at about 0.1, for 50 wishlist books, on commercial OCR text |

These were measured separately on different data. They must not be multiplied together or presented as end-to-end accuracy.

## Architecture and decisions

The architecture is still proposed. TD-003, TD-007 and TD-008 are accepted; see [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md). BF-13 recommends PaddleOCR, and BF-17 recommends the `blend` matcher on main and full titles. Nothing has moved to `src/` yet.

## Open questions and blockers

- **Blocker for BF-03 (OQ-5):** training data. The developer is downloading the chosen Roboflow datasets listed in [DATASETS_AND_LICENSES.md](DATASETS_AND_LICENSES.md) and confirming their licenses.
- book-spine-ocr has no license, so it is for private evaluation only.
- OQ-4 and OQ-7 to OQ-9 are in [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).

## Known limits

- The laptop runs short of memory in normal use. Run one heavy job at a time, with at most 3 workers.
- `python` is not on the PATH there. Use `py -3.12` or an environment's own `python.exe`.
- PaddleOCR runs there only with `enable_mkldnn=False`.
- No model has been run in `detection` or `tracking`.
- The CUDA and Colab instructions are untested.

## Next task

BF-18: add author evidence to the BF-17 matcher and compare on the same split. When Roboflow zips are in `datasets/roboflow/`, switch to preparing BF-03.

## Commands to resume

```powershell
git status
.\.venv-core\Scripts\python.exe -m pytest
.\.venv-core\Scripts\python.exe -m ruff check . --exclude datasets
```
