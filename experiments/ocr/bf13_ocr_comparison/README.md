# BF-13 — OCR comparison (early look)

- **Status:** Evaluated on ready-cut crops. To be repeated on our own detector's crops.
- **Date:** 2026-12-31
- **Hypothesis:** PP-OCR models beat Tesseract on stylized spines.
- **Data, local use only:** 150 test and 40 dev spines, half from ShelfAura (shelf photos of at least 1000 px) and half from book-spine-ocr (sharp library spines). Mostly English.
- **Settings:** [config.yaml](config.yaml). Every engine reads identical images.
- **Hardware:** the 16 GB laptop, CPU only

## Method

Each spine is turned upright, resized to 640–1280 px long, and read in three directions: upright, turned left and turned right.

- **Title words read:** share of the printed title's words found in the text, allowing small spelling errors.
- **Title identified:** the right title scores highest among 1,000+ titles, using the best matcher from [BF-17](../../matching/bf17_fuzzy_matching/README.md). A longer title wins a tie. This rule was added after seeing the first results, and applies to every engine.
- **Best rotation:** keep the direction with the most confident text. No answer is needed to choose it.

## Results on test (150 spines, best rotation)

| Engine | Title words read | Title identified (95% interval) | Among top 5 | ShelfAura / book-spine-ocr | Median seconds per spine |
| --- | --- | --- | --- | --- | --- |
| **PaddleOCR PP-OCRv6 small** | **0.84** | **0.88** (0.83–0.93) | 0.97 | 0.83 / 0.93 | 4.6 |
| PaddleOCR PP-OCRv6 tiny | 0.78 | 0.79 (0.73–0.86) | 0.89 | 0.71 / 0.88 | 1.0 |
| EasyOCR | 0.62 | 0.61 (0.53–0.69) | 0.69 | 0.57 / 0.65 | 4.0 |
| Tesseract, sparse text mode | 0.48 | 0.47 (0.39–0.55) | 0.53 | 0.37 / 0.57 | 0.7 |
| Tesseract, block mode | 0.44 | 0.44 (0.37–0.51) | 0.55 | 0.37 / 0.51 | 0.7 |

Compared on the same spines, small beats tiny by 0.09 (0.03–0.14), and tiny beats EasyOCR by 0.18 (0.10–0.26).

**Rotation matters for every engine.** Reading only the upright image, PaddleOCR small identifies 0.61, EasyOCR 0.18 and Tesseract 0.11. Joining the text of all three directions reads slightly more words (0.87) but identifies no more titles (0.87), so the simpler best rotation is preferred.

## Failure cases (PaddleOCR small)

- Title and author printed in different directions, so one rotation holds only part of the text ("Early Western Travels").
- Very small or decorative lettering ("Holes" at 19 px wide, "Wicked").
- Crops showing several books or a front cover.
- Titles split across lines or joined into one word ("TARGETTOKYO").
- Some labels do not match the visible title, or are cut short. These were left in.

## Limits

- 150 spines is a small sample, and only 9 are under 40 px wide.
- Crops were already cut out, so real results will be lower.
- Speed is a rough guide. The laptop was short of memory, and PaddleOCR ran without its oneDNN acceleration, which fails in paddlepaddle 3.3.1 on this computer. Phone speed is unknown.

## Conclusion

The hypothesis holds. Use **PaddleOCR** and stop work on Tesseract and EasyOCR for English. Use small for accuracy, and keep tiny as the candidate for phones: its models take about 7 MB on disk, against 31 MB for small. All four model files are Apache-2.0.

## Reproduce

```powershell
.\.venv-core\Scripts\python.exe scripts\download_datasets.py shelfaura book-spine-ocr
.\.venv-core\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\prepare.py
.\.venv-paddle\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\run.py paddle_small
.\.venv-paddle\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\run.py paddle_tiny
.\.venv-easyocr\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\run.py easyocr
.\.venv-easyocr\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\run.py tesseract_sparse
.\.venv-easyocr\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\run.py tesseract_block
.\.venv-core\Scripts\python.exe experiments\ocr\bf13_ocr_comparison\score.py
```

Run the engines one at a time on a 16 GB computer.

## Next action

Repeat on detector crops after BF-03. Test tiny and small in a phone browser (BF-30).
