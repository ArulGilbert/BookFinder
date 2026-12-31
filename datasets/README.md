# Datasets

Images are not committed. Git ignores everything here except this file and `annotations/`.

Before downloading a dataset, check its entry in the [license register](../docs/DATASETS_AND_LICENSES.md). Place each one in its own folder, for example `datasets/library-dataset/`, and record its source, date and checksums.

How to choose and prepare training data is in [data preparation](../docs/DATA_PREPARATION.md). Save Roboflow downloads in `datasets/roboflow/`.

`annotations/` is for split lists and annotations that we created or may redistribute. Do not commit restricted annotations or photos showing people or private information.

Download and verify the current datasets from the repository root:

```powershell
.\.venv-core\Scripts\python.exe scripts\download_datasets.py open-shelves shelfaura library-dataset book-spine-ocr
```
