# Session handoff

**Updated:** 2026-12-30
**Status:** Phases 0 and 1 complete.

## Completed

- Repository structure, documentation, license register and experiment register.
- Five Python 3.12 environments, lock files, `setup.ps1` and setup instructions.
- Dataset download script with checksums.
- Shared split and detection-metric code in `benchmarks/`, with tests.
- BF-01 and BF-02.

## Experiments run

| ID | Actual result |
| --- | --- |
| [BF-01](../experiments/detection/bf01_dataset_inspection/README.md) | Three datasets inspected. None can train a detector we can release. Published Open Shelves splits leak, so we use our own |
| [BF-02](../experiments/detection/bf02_opencv_baseline/README.md) | Best classical method: recall 0.36, precision 0.53 on 74 test photos at IoU 0.5 |

## Architecture and decisions

The architecture is still proposed. TD-003, TD-007 and TD-008 are accepted; see [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md).

## Open questions and blockers

- OQ-5: training data for a releasable detector. The developer is checking the list in [DATASETS_AND_LICENSES.md](DATASETS_AND_LICENSES.md).
- OQ-4 and OQ-6 to OQ-9 are in [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).

## Known limits

- The laptop runs short of memory in normal use. BF-02 stalled with 6 workers and finished with 3.
- `python` is not on the PATH there. Use `py -3.12` or an environment's own `python.exe`.
- Only `core` has done real work. The other environments import, but no model has been run.
- The CUDA and Colab instructions are untested.

## Next task

BF-13 early look: compare PaddleOCR, EasyOCR and Tesseract on ShelfAura crops from photos of at least 1000 pixels. Then BF-17, then a Colab notebook for BF-03.

## Commands to resume

```powershell
git status
.\.venv-core\Scripts\python.exe -m pytest
.\.venv-core\Scripts\python.exe -m ruff check . --exclude datasets
```
