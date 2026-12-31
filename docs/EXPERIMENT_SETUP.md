# Experiment setup

All five environments were created and import-tested on 2026-12-30. Installation steps for a new laptop are in [requirements/README.md](../requirements/README.md).

## Environments

Python 3.12, one virtual environment per group (see [TD-003](TECHNICAL_DECISIONS.md)).

| Environment | Main packages | Imports on Windows, Python 3.12 |
| --- | --- | --- |
| `.venv-core` | opencv-python-headless 5.1.0.95, numpy 2.4.6, scipy 1.17.1, rapidfuzz 4.0.1, zxing-cpp 3.2.3, onnxruntime 1.32.0, pycocotools 2.0.11, jiwer 4.0.0, pytest 9.2.0, ruff 0.17.8 | Yes |
| `.venv-detection` | rfdetr 1.14.2, torch 2.16.0, torchvision 0.29.2 | Yes, CPU only, without the `train` extra |
| `.venv-tracking` | trackers 2.7.2 | Yes |
| `.venv-paddle` | paddleocr 3.8.0, paddlepaddle 3.3.1 | Yes; uses OpenCV 4.10 |
| `.venv-easyocr` | easyocr 1.7.2 | Yes |

`core`, `paddle` and `easyocr` have been used for real work. `detection` and `tracking` import, but no model has been run in them.

Notes:

- Tesseract is a separate program; `pytesseract` 0.3.13 only calls it. Version 5.4.0 is installed on the current laptop.
- PaddleOCR needs `enable_mkldnn=False` with paddlepaddle 3.3.1 on the current laptop; otherwise it stops with `NotImplementedError`.
- For GPU training on Windows, install PyTorch from the CUDA index on pytorch.org; the default Windows wheel is CPU-only.
- OpenCV 5 is a new major version. Many tutorials target OpenCV 4.
- `trackers` installs `opencv-python` as a dependency. Do not add the headless build to the same environment.
- Exact versions are locked in `requirements/lock/`.

## Layout and configuration

```text
experiments/<area>/bfNN_short_name/
├── README.md        # record, from the template in EXPERIMENTS.md
├── config.yaml      # every parameter, including the seed
├── run.py
└── outputs/         # ignored by Git
    └── <run-id>/    # resolved config, environment, metrics.json, log, images
```

- Each run creates a new folder and never overwrites an earlier one.
- Each run records the commit, dataset version, split hash, seed, package versions and hardware.
- Small summary metrics go in the experiment README; large outputs stay out of Git.
- Notebooks are for exploration. Reported numbers must come from scripts.

## Hardware

| Machine | Verified | Suitable for |
| --- | --- | --- |
| Current laptop: Core i7-1355U, 15.7 GB RAM, Intel Iris Xe | Yes, 2026-12-30 | Coding and small inference. In normal use little RAM is free, so keep to about 3 workers |
| RTX 4050 (6 GB), 32 GB RAM | **No**; available but not with the developer now | GPU inference, larger pipelines |
| Google Colab T4 (16 GB) | No | **All fine-tuning** (developer's preference), Kaggle as backup |
| Android phone and iPhone | Not identified | BF-30 to BF-33 |

## Compute per experiment

| Where | Experiments |
| --- | --- |
| Current laptop (CPU) | BF-01, 02, 08–19, 21–24, 26, 27, and generating BF-28. Those that need a detector use saved detections |
| Google Colab | Fine-tuning in BF-03, 04, 06, 07, 25, 28 |
| RTX 4050, when available | BF-05, BF-20, BF-29, BF-33 and heavier inference |
| Real phones | BF-30, BF-31, BF-32, device part of BF-33 |

Training time is not estimated, because nothing has been measured. Before each full run, time one short epoch, record peak memory, and work out the total from that. RF-DETR can choose a batch size automatically on CUDA and supports gradient accumulation, which helps on 6 GB.

Cloud sessions can end unexpectedly: save checkpoints, and do not upload private or restricted images.
