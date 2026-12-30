# Benchmark protocol

Applies to every experiment. Results are listed in the [experiment register](../docs/EXPERIMENTS.md).

## Splits

- Fixed training, validation and test sets, stored as versioned lists.
- Split by original shelf or scene, never by crop. Keep split images, burst shots and overlapping photos of one shelf together.
- Choose settings on validation data. Use the test set only for final evaluation.
- Synthetic images may be used for training, never as the only evaluation.
- Results from different datasets or protocols are not directly comparable. Say so when showing them together.

## Record for every run

Dataset version and split, model architecture and version, weights source, configuration, hardware, runtime, metrics, qualitative examples and failure cases.

## Metrics

| Area | Metrics |
| --- | --- |
| Detection | Precision, recall, mAP50, mAP50:95, IoU |
| Segmentation | Mask IoU, mask AP |
| OCR | Character error rate, word error rate, recognition accuracy |
| Matching | Precision, **recall**, Recall@K, mean reciprocal rank where appropriate, false-match rate, false-negative rate |
| Tracking | ID switches, fragmentation, track consistency, duplicate alerts |
| Deployment | Latency, FPS, model size, peak memory, CPU/GPU use, battery, offline success, device compatibility |

## Rules

- **Wishlist matching recall is the headline metric.** Always report false matches with it.
- Score OCR against human transcriptions of the spine. Catalogue titles and other OCR output are not ground truth.
- For latency, state the device, exclude warm-up, and report median and 95th percentile.
- Break results down by lighting, tilt, spine width, occlusion, orientation and language when sample sizes allow.
- Report the number of images and books. Avoid firm conclusions from small samples.
- Set acceptance thresholds only after baselines exist.
