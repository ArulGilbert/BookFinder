# Open questions

## Needs the developer

| ID | Question | Why it matters | Suggestion |
| --- | --- | --- | --- |
| OQ-4 | Which wishlist entry methods are in the MVP? | Cover scanning and import add a lot of scope | Manual, ISBN and optional online search first |
| OQ-5 | What will we train a releasable detector on? | None of the three inspected datasets allows it | Check the first-priority list in the [license register](DATASETS_AND_LICENSES.md); also photograph shelves yourself, without people |
| OQ-6 | Do you have, or want to pay for, IEEE DataPort access? | Largest suitable dataset found | Check the free options first |
| OQ-7 | May AGPL Ultralytics models be benchmarked outside the project? | They cannot ship in an Apache-licensed app | Use YOLOX for BF-06 instead |
| OQ-8 | How should BF-25 (DeepSORT) be done, given that the original code is GPL-3.0? | It cannot be copied into the project | Compare BoT-SORT with ReID from `trackers`, or use a permissive reimplementation after review |
| OQ-9 | Which Indian languages come first? | Model coverage differs by script (below) | Choose from languages you can read and verify |

## Answered

| ID | Answer | Date |
| --- | --- | --- |
| OQ-1 | Code and small inference on the 16 GB laptop. Fine-tuning on Google Colab. The RTX 4050 laptop is available later for heavier work | 2026-12-30 |
| OQ-2 | Fully offline scanning is the goal, reached step by step; not required in full for the first web release | 2026-12-30 |
| OQ-3 | No user accounts in the MVP | 2026-12-30 |

### Indian-language model availability

Confirms that models exist, not that they read spines well.

| Engine | Found | Not found |
| --- | --- | --- |
| PP-OCRv5 mobile | Devanagari, Tamil, Telugu | Bengali, Gujarati, Kannada, Malayalam, Punjabi |
| PP-OCRv6 | None: covers Chinese, English, Japanese and 46 Latin-script languages | All Indian scripts |
| Tesseract | Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Punjabi, Tamil, Telugu, Urdu | — |
| EasyOCR | Devanagari, Bengali, Tamil, Telugu, Kannada | Others not checked |

## To be answered by experiments

| Question | Experiments |
| --- | --- |
| Which detector gives the best accuracy and speed balance? | BF-02, 03, 06, 07 |
| Is instance segmentation necessary, or are boxes sufficient? | BF-04, 05, 09 |
| Which OCR engine is best on narrow and vertical spines? | BF-11 to BF-14 |
| Which languages can be supported reliably? | BF-15 |
| Which embedding model suits uncertain OCR? | BF-20 |
| Is global assignment necessary at first? | BF-21 |
| Is a PWA sufficient for continuous scanning? | BF-30, 31 |
| When should we move to native mobile? | BF-30 to BF-32 |

## Later product design

- How should edition differences be handled?
- What synchronization architecture should be used?
- How many false alerts per scan are acceptable in exchange for higher recall?
