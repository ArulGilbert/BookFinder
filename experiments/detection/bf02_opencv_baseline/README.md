# BF-02 — OpenCV baseline

- **Status:** Evaluated
- **Date:** 2026-12-30
- **Hypothesis:** edges, lines and geometry separate upright, distinct spines but fail on similar colours, tilt and clutter.
- **Dataset:** Open Shelves v8, split v1 (75 dev, 74 test photos). Local evaluation only.
- **Configuration:** `config.yaml`. Settings chosen by F1 on dev; test scored with the chosen settings only.
- **Hardware:** Core i7-1355U, CPU. OpenCV 5.1.0, Python 3.12.
- **Reproduce:** `.\.venv-core\Scripts\python.exe experiments\detection\bf02_opencv_baseline\run.py` (1 to 2 minutes; add `--methods profile` for one method)

## Methods

- **contours:** cut the image along strong edges and keep long, thin regions.
- **lines:** pair neighbouring long, near-vertical Hough lines.
- **profile:** straighten the photo, find shelf rows, and treat strong edge columns as gaps between books. Uses brightness and colour edges.

## Results

Test set, 1,670 books, mask IoU of at least 0.5:

| Method | Precision | **Recall** | F1 | Recall at IoU 0.75 | Dev recall | Median time |
| --- | --- | --- | --- | --- | --- | --- |
| contours | 0.29 | 0.10 | 0.15 | 0.04 | 0.16 | 65 ms |
| lines | 0.57 | 0.31 | 0.40 | 0.10 | 0.49 | 137 ms |
| **profile** | 0.53 | **0.36** | 0.43 | 0.17 | 0.59 | 49 ms |

Recall of `profile` by spine thickness in the 640-pixel image:

| Thickness | Books | Recall |
| --- | --- | --- |
| Under 15 px | 267 | 0.01 |
| 15–30 px | 695 | 0.33 |
| 30 px or more | 708 | 0.52 |

A second run gave identical accuracy figures. Times are per 640 × 640 image, measured with several workers running on a laptop in normal use, so treat them as approximate.

## Failure cases

- **Mixed orientation:** it assumes all books in a photo stand or all lie, so stacks beside upright books are missed.
- **Wrong orientation:** one mistake loses the whole photo.
- **Uneven heights:** every book in a row gets the same top and bottom.
- **Thin books** are merged with their neighbours.
- **Bold lettering and stripes** split one book into several.

## Limits

- Recall drops from 0.59 on dev to 0.36 on test. The scenes differ, and with 32 scenes the result depends on which ones land in each split.
- The chosen minimum width was the largest value tried, and it nearly rules out books under 15 px. A smaller value would find some of them at the cost of more false boxes.
- Unlabelled background books count as false detections, so true precision may be higher.

## Conclusion

The hypothesis holds. Classical methods find about a third of the books, far too few for a product where missed books matter most. `profile` is the **baseline to beat** in BF-03. It is not proposed for the app.

## Next action

BF-03: a trained detector on the same test split.
