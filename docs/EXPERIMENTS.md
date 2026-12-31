# Experiment register

As of 2026-12-31, four of 33 experiments are evaluated. The rest are **Proposed**.

| ID | Status | Result | Record |
| --- | --- | --- | --- |
| BF-01 | Evaluated | Three datasets inspected; leak-free split frozen; none can train a releasable detector | [Record](../experiments/detection/bf01_dataset_inspection/README.md) |
| BF-02 | Evaluated | Best classical method: recall 0.36, precision 0.53 at IoU 0.5 on test. Baseline to beat | [Record](../experiments/detection/bf02_opencv_baseline/README.md) |
| BF-13 | Evaluated, early look | PaddleOCR small identifies 0.88 of 150 titles, tiny 0.79, EasyOCR 0.61, Tesseract 0.47. Trying three rotations is essential | [Record](../experiments/ocr/bf13_ocr_comparison/README.md) |
| BF-17 | Evaluated | Best title matcher: recall 0.93 at about 1 false alert per photo, 0.83 at about 0.1, on commercial OCR text | [Record](../experiments/matching/bf17_fuzzy_matching/README.md) |

Status values: Proposed → Implemented → Executed → Evaluated → Accepted or Rejected. Writing the code only makes an experiment Implemented.

Every experiment follows the [benchmark protocol](../benchmarks/README.md) and [experiment setup](EXPERIMENT_SETUP.md). When one is started, copy the [record template](#record-template) to `experiments/<area>/bfNN_short_name/README.md` and link it here. Until then its configuration, results, failure cases and conclusion are empty by definition.

**Compute:** `CPU` runs on any development machine. `GPU-6` is expected to fit the RTX 4050 (6 GB), to be confirmed. `GPU-16` should use a Colab or Kaggle T4. `Device` needs real phones.

**Data:** `LIB` Library Dataset, `SHELF` annotated shelf photos: Open Shelves and ShelfAura for local evaluation, plus BookFinder's own photos (to be created), `SPINE` a license-cleared spine detection dataset (not yet chosen), `VIDEO` own shelf videos (to be created), `SYN` synthetic shelves from BF-28.

## Track A — Spine detection

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-01 | Dataset inspection | Public data covers OCR and matching, but not spine localization for English shelves | LIB, SPINE candidates | Check files, annotations, classes, dimensions, duplicates and licenses; fix the splits | CPU | — | Done |
| BF-02 | OpenCV baseline | Edges, lines and geometry separate upright, distinct spines but fail on similar colours, tilt and clutter | SHELF | Edge detection, contours, line detection, colour segmentation, geometric constraints, shelf and book boundary heuristics | CPU | BF-01 | Done |
| BF-03 | RF-DETR detection | A fine-tuned detector clearly beats BF-02 on recall | SPINE, SHELF | Fine-tune Nano and Small; try Medium if justified | GPU-16 | BF-01 | Colab notebook, when the training data arrives |
| BF-04 | RF-DETR segmentation | Masks give better crops than boxes for tilted spines | SPINE with polygons | Fine-tune Seg-Nano and Seg-Small; compare downstream OCR with BF-03 | GPU-16 | BF-03 | Confirm polygon data |
| BF-05 | SAM-assisted refinement | Prompting SAM 2 with detector boxes improves boundaries, but is too slow for phones | SHELF | Refine BF-03 boxes; also test as an annotation aid | GPU-6 or GPU-16 | BF-03 | — |
| BF-06 | Alternative detectors | RF-DETR's advantage on COCO may not carry over to dense, thin spines | SPINE, SHELF | RT-DETR and a YOLO-family model; YOLOX is Apache-2.0, Ultralytics is AGPL-3.0 | GPU-16 | BF-03 | Resolve OQ-7 |
| BF-07 | Lightweight detector | A model under about 10M parameters keeps most of the recall at a browser-friendly size | SPINE, SHELF | D-FINE-N (3.8M parameters, Apache-2.0) and other small models | GPU-6 | BF-03 | — |

## Track B — Preprocessing

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-08 | Perspective correction | Rectifying spines lowers character error rate on angled photos | SHELF | Homography from spine corners or shelf lines | CPU | BF-02 | — |
| BF-09 | Spine crop extraction | Rotated or masked crops beat axis-aligned crops for tilted books | SHELF | Compare crop types and padding by OCR error | CPU | BF-02 | — |
| BF-10 | Image enhancement | Gains depend on the defect; applying it everywhere may harm OCR | SHELF, by defect | Denoising, contrast, sharpening, glare, low light, blur; one at a time | CPU | BF-13 | — |
| BF-11 | Orientation handling | Trying several rotations and keeping the best is a strong simple baseline | SHELF | 0/90/180/270 scoring against an orientation classifier; stacked vertical letters | CPU | BF-13 | — |
| BF-12 | Occlusion and narrow spines | Narrow spines are limited by pixel width, so there is a minimum usable resolution | SHELF | Break results down by spine width, occlusion and density | CPU | BF-03, BF-13 | — |

## Track C — OCR

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-13 | OCR comparison | PP-OCR mobile models beat Tesseract on stylized spines | SHELF transcriptions | PaddleOCR, Tesseract, EasyOCR on identical crops | CPU | BF-09 | Early look done; repeat on detector crops |
| BF-14 | Detection + recognition combinations | Whole-spine recognition can skip text detection for simple spines | SHELF | Mix PP-OCRv5 and v6 detection and recognition tiers | CPU | BF-13 | — |
| BF-15 | Multilingual and rotated text | Coverage and accuracy vary sharply by script | SHELF in target languages | Evaluate per language and orientation, using the language data actually shipped | CPU | BF-13 | Pick languages (OQ-9) |
| BF-16 | OCR aggregation | Combining frames beats the single best frame | VIDEO | Voting, confidence weighting, alignment | CPU | BF-13, BF-22 | — |

## Track D — Matching

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-17 | Exact and fuzzy matching | Fuzzy matching handles most OCR noise for small wishlists | LIB | Normalization, exact match, RapidFuzz scorers | CPU | BF-01 | Done |
| BF-18 | Title and author | Author evidence cuts false matches for short or common titles, and recovers unread titles | LIB | Weighted evidence; handle a missing author | CPU | BF-17 | **Ready to start** |
| BF-19 | ISBN and barcode | Rarely useful on spines; useful for covers and adding books | Own cover photos | zxing-cpp, checksum validation, OCR'd ISBNs | CPU | — | — |
| BF-20 | Embedding matching | Helps when OCR is badly incomplete, but costs memory | LIB | Text and image-text embeddings compared with BF-18 | CPU or GPU-6 | BF-18 | — |
| BF-21 | Global assignment | Helps when similar titles compete; adds little for small wishlists | LIB | SciPy linear sum assignment with a "no match" option | CPU | BF-18 | — |

## Track E — Tracking

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-22 | IoU association | Enough for slow panning; fails on fast movement because spines are thin | VIDEO | Greedy and optimal IoU matching | CPU | BF-03 | Record video |
| BF-23 | Optical flow | Books are static, so estimating camera motion fixes most BF-22 failures | VIDEO | Sparse flow and global motion compensation | CPU | BF-22 | — |
| BF-24 | ByteTrack | Low-confidence detections reduce fragmentation | VIDEO | `trackers` implementation | CPU | BF-22 | — |
| BF-25 | DeepSORT | Appearance features add little for near-identical spines | VIDEO | Resolve OQ-8 first: the original code is GPL-3.0 | GPU-6 | BF-22 | — |
| BF-26 | OCR-assisted association | Text identity recovers books that leave and re-enter the frame | VIDEO | Combine position and text similarity | CPU | BF-22, BF-16 | — |
| BF-27 | Confidence aggregation | Accumulated evidence reduces false and duplicate alerts without losing recall | VIDEO | Temporal scoring, alert thresholds, one alert per track | CPU | BF-26 | — |

## Track F — Synthetic data

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-28 | Synthetic shelves | Adding synthetic data to real data improves detection on real tests; synthetic alone does not suffice | SYN, tested on SHELF | Vary dimensions, colours, fonts, orientation, density, occlusion, perspective, glare, blur, lighting and script; log the license of every asset | CPU to generate, GPU to train | BF-03 | — |

## Track G — Deployment

| ID | Experiment | Hypothesis | Data | Method | Compute | Needs | Next action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BF-29 | Python end-to-end | The selected parts work together; most missed books come from OCR | SHELF | Command-line pipeline producing annotated images and JSON | CPU or GPU-6 | A–D selections | — |
| BF-30 | Browser inference | A small detector and mobile OCR run acceptably for photos in a phone browser | SHELF | ONNX Runtime Web with WebGPU and a WASM fallback | Device | BF-07, BF-13 | Consider an early spike (OQ-2) |
| BF-31 | Offline PWA | Models can be stored and run with the network off, and survive restarts | SHELF | Airplane-mode test of the full scan and match flow | Device | BF-30 | — |
| BF-32 | Native inference | Native gives better sustained speed and battery life | SHELF, VIDEO | ONNX Runtime React Native or alternatives | Device | BF-30 | — |
| BF-33 | Optimization | INT8 cuts size to about a quarter with a small recall loss | SHELF | Quantization, pruning, size, memory and runtime tuning | GPU-6, Device | BF-30 | — |

## Proposed execution order

1. **Data and baseline:** BF-01, BF-02, BF-17 and an early look at BF-13 (done). Then BF-18, while training data is downloaded.
2. **Feasibility spike:** a small part of BF-30 with an untuned model on a real phone, to test the offline PWA assumption early.
3. **Detection:** BF-03, BF-07, BF-06, BF-04, BF-05.
4. **Crops and OCR:** BF-09, BF-13, BF-11, BF-08, BF-14, BF-10, BF-12, BF-15.
5. **Matching:** BF-21, BF-20, BF-19.
6. **Synthetic data:** BF-28, once real-data results show what is missing.
7. **Integration:** BF-29.
8. **Tracking:** BF-22, BF-23, BF-24, BF-16, BF-26, BF-27, BF-25.
9. **Deployment:** BF-30, BF-31, BF-33, BF-32.

## Record template

```markdown
# BF-nn — Name

- Status:
- Date and commit:
- Hypothesis:
- Dataset, version and split:
- Method:
- Configuration file:
- Model, version and weights source:
- Hardware and runtime:
- Command to reproduce:

## Results
## Qualitative examples
## Failure cases
## Conclusion
## Next action
```
