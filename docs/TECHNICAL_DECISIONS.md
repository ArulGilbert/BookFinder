# Technical decisions

Status values: **Proposed**, **Preferred** (developer's direction, not yet validated), **Accepted**, **Superseded**. Product decisions are in [PRD section 11](PRD.md#11-approved-decisions).

## TD-001 — Web-first PWA stack

- **Date and status:** 2026-12-30, Preferred
- **Decision:** React, TypeScript, PWA, IndexedDB, service workers.
- **Context:** Approved web-first direction with offline operation.
- **Alternatives:** Other web frameworks; native mobile from the start.
- **Evidence:** None measured yet.
- **Trade-offs:** Easy distribution and one codebase, but less control over camera, memory and sustained inference. Go native earlier if BF-30 or BF-31 fails.

## TD-002 — ONNX as the model exchange format

- **Date and status:** 2026-12-30, Preferred
- **Decision:** Export models to ONNX; run them in the browser with ONNX Runtime Web, using WebGPU where available and WASM as the fallback.
- **Context:** The same model should be testable on desktop, in browsers and possibly on native.
- **Alternatives:** TensorFlow.js, LiteRT, PaddleOCR.js for the OCR stage (it also runs on ONNX Runtime).
- **Evidence:** `rfdetr` ships an `onnx` extra and PaddlePaddle publishes ONNX versions of PP-OCRv5 and v6. WebGPU is in Chrome on Android 12+ with Qualcomm or ARM GPUs, and in Safari from iOS 26 ([web.dev](https://web.dev/blog/webgpu-supported-major-browsers)).
- **Trade-offs:** Older phones will use slower WASM. `onnxruntime-react-native` (1.24.3) is well behind `onnxruntime-web` (1.31.1), so operator support must be checked on both.

## TD-003 — Python 3.12 with separate environments

- **Date and status:** 2026-12-30, Accepted
- **Decision:** Python 3.12, with separate environments for core, detection, tracking, PaddleOCR and EasyOCR.
- **Context:** The available Python versions are 3.11 and 3.14.
- **Alternatives:** 3.11 (excluded by the newest NumPy and SciPy); 3.13 (no Windows wheel for zxing-cpp 3.2.3); 3.14 (no PaddlePaddle wheel).
- **Evidence:** All five environments were installed and import on Windows with 3.12. PaddleOCR 3.8.0 resolved to opencv-contrib-python 4.10 and NumPy 2.3.5, while the others resolved to OpenCV 5.1 and NumPy 2.4.6.
- **Trade-offs:** Several environments to maintain, but no forced downgrades. Stages exchange files, which also keeps them decoupled.

## TD-004 — Apache-compatible components by default

- **Date and status:** 2026-12-30, Proposed
- **Decision:** Production candidates must have permissive code and weights. AGPL, GPL, PML and custom licenses need the developer's approval.
- **Context:** Apache 2.0 is the preferred project license.
- **Alternatives:** Relicense the project; buy commercial licenses.
- **Evidence:** [License register](DATASETS_AND_LICENSES.md).
- **Trade-offs:** Rules out Ultralytics YOLO and the smallest RF-DETR models. YOLOX and D-FINE are permissive alternatives.

## TD-005 — Build a small BookFinder evaluation set

- **Date and status:** 2026-12-30, Proposed, needs developer input (OQ-5)
- **Decision:** Photograph and annotate our own shelves, including spine outlines and human transcriptions.
- **Context:** No inspected dataset combines outlines, transcriptions, readable resolution and a license that allows release.
- **Alternatives:** Paid IEEE DataPort access; Roboflow datasets once checked; synthetic data only.
- **Evidence:** [BF-01](../experiments/detection/bf01_dataset_inspection/README.md).
- **Trade-offs:** Manual effort, but clear rights, a relevant domain and trustworthy ground truth.

## TD-006 — Detector size matters as much as accuracy

- **Date and status:** 2026-12-30, Proposed
- **Decision:** Judge detectors on recall and download size together from the start.
- **Context:** Users must download the model to scan offline.
- **Evidence:** Published parameter counts: RF-DETR Nano 30.5M, D-FINE-N 3.8M. At 4 bytes per parameter that is roughly 122 MB and 15 MB; INT8 would be about a quarter. These are calculations, not measured files.
- **Trade-offs:** RF-DETR may serve as the accuracy reference while a smaller model ships.

## TD-007 — Fine-tune on Google Colab

- **Date and status:** 2026-12-30, Accepted (developer's preference)
- **Decision:** Prepare data and code on the laptop, fine-tune on Colab, and bring the weights back for local evaluation.
- **Alternatives:** RTX 4050 laptop, Kaggle.
- **Evidence:** The working laptop has no NVIDIA GPU and little free memory.
- **Trade-offs:** Sessions can end early, so checkpoints must be saved. Only upload data whose license allows it.

## TD-008 — Classical detection is a baseline, not a product candidate

- **Date and status:** 2026-12-30, Accepted
- **Decision:** Keep the BF-02 `profile` method as the baseline to beat, and move to trained detectors.
- **Evidence:** Test recall 0.36 at IoU 0.5, and 0.01 for spines under 15 px. See [BF-02](../experiments/detection/bf02_opencv_baseline/README.md).
- **Trade-offs:** Trained detectors need data and larger downloads.

## Undecided

Detector, segmentation versus boxes, OCR engine, matching method, tracker, native framework and annotation tool. Each waits for its experiments.
