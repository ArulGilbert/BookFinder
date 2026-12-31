# BF-17 — Exact and fuzzy title matching

- **Status:** Evaluated
- **Date:** 2026-12-31
- **Hypothesis:** fuzzy matching handles most OCR noise for small wishlists.
- **Data:** Library Dataset, 6,510 spines with one clear book each, from 384 photos. Local use only.
- **Split:** half the photos for dev, half for test (192 each). Halves of one photo, and photos that share a book, stay together.
- **Settings:** [config.yaml](config.yaml)
- **Reproduce:** `.\.venv-core\Scripts\python.exe experiments\matching\bf17_fuzzy_matching\run.py` with `--forms full_title main_title` (3 minutes on the laptop), then with `--forms either --methods token_set_ratio blend` (1 minute)

## Method

Each spine's text is compared with its true title, and with 3,000 random titles from the library's catalogue. The threshold is set on dev to allow a fixed number of false alerts per photo, for a wishlist of 50 books. It is then applied once to test.

- **Recall:** share of spines matched to their true title.
- **Main title:** the part before a colon, bracket or slash, because spines often leave out the subtitle.
- **Either:** the better score of main title and full title.
- **blend:** average of RapidFuzz `partial_ratio` and `token_set_ratio`.

## Results on test (3,220 spines)

| Title used | Matcher | Recall at about 0.1 false alerts per photo | Recall at about 1 false alert per photo |
| --- | --- | --- | --- |
| Main | exact | 0.58 (0.04 alerts) | 0.58 (0.04 alerts) |
| Main | ratio | 0.50 | 0.61 |
| Main | WRatio | 0.62 (0.03 alerts) | 0.62 (0.03 alerts) |
| Main | partial_ratio | 0.72 | 0.82 (0.57 alerts) |
| Main | word_coverage (own, weighted by rarity) | 0.76 | 0.89 |
| Main | token_set_ratio | 0.78 | 0.89 |
| Main | blend | 0.81 | 0.90 |
| Either | token_set_ratio | 0.80 | 0.91 |
| **Either** | **blend** | **0.83** | **0.93** |

Dev and test agree within about 0.02. Using only the full title is worse for every matcher (best 0.84). `exact` and `WRatio` produce few distinct scores, so they cannot use the whole budget.

## Failure cases

- **The title was not read at all.** Most remaining misses contain only the author or the shelf label, for example "9 Ben". No title matcher can fix these.
- **Merged words:** "CAOSALESAULES" for "Caos a les aules".
- **Cut-off titles:** "Toi Nora We" for "Nora Webster".
- **Short, common titles** cause many of the false alerts, so the threshold depends on which titles are in the wishlist.

## Limits

- The text comes from a commercial OCR service, not from an engine we can ship. BF-13 covers those.
- Spanish and Catalan library books with call-number labels. English shelves may differ.
- Every spine was already cut out, so missed detections are not counted.
- False alerts grow with the wishlist: 200 books give about four times as many.

## Conclusion

The hypothesis holds. The `blend` matcher on `either` title is the baseline to beat. It uses only RapidFuzz (MIT).

## Next action

BF-18: use the author, which often survives when the title does not. Consider a stricter threshold for very short titles.
