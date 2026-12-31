# Data preparation

How datasets are chosen and prepared for training. License status is in the [license register](DATASETS_AND_LICENSES.md).

## Separate models, separate data

BookFinder uses two models in a row, and each needs different data:

| Step | Job | Data it needs | Labels | Plan |
| --- | --- | --- | --- | --- |
| Detector | Find every book spine in a shelf photo | Whole shelf photos | One outline per book, one class: `book_spine` | Fine-tune on Colab (BF-03, BF-04) |
| OCR | Read the text on one spine | Crops of single spines | The title and author as printed | Use a ready-made engine; fine-tune only if it is the weak point |
| Matching | Compare the text with the wishlist | Pairs of read text and true title | Title | No training so far |

One dataset does not need to have both. The language of the books does not matter for the detector, because it learns the shape of a spine, not its text. It does matter for OCR.

## What to look for

**Detector data**

- Whole shelves with many books, not single books or front covers.
- **Every** visible spine outlined. Unlabeled books teach the detector to ignore books.
- Outlines (instance segmentation) preferred: a box can be made from an outline, but not the reverse.
- Variety: home, shop and library shelves; tilted, stacked and thin books; different light and phones.
- Original photos. Many Roboflow projects contain rotated or recoloured copies, so check the source image count.
- A stated license that allows commercial use, such as CC BY 4.0 or MIT, and photos that look like the uploader's own.

Aim for about 500 to 1,000 different source photos first. Add more only if the results show what is missing.

**OCR data**

- Sharp crops where a person can read the title, with the text as printed on the spine.
- The languages we intend to support.

## Steps

1. **Download** from Roboflow with your own account: a dataset version **without** augmentation and without resizing, in *COCO Segmentation* format. Save the zip as `datasets/roboflow/<owner>__<project>.zip`. Do not commit it.
2. **Inspect**: count photos and outlines, view samples, and find missing labels, broken outlines and watermarks (as in BF-01).
3. **Merge** into one COCO file with the single class `book_spine`. Drop classes such as author or title boxes.
4. **Remove duplicates** within and between datasets, including rotated copies. Remove anything that also appears in Open Shelves, which is our test set.
5. **Split by shelf** into training and validation. Copies and video frames of one shelf stay together.
6. **Record** which source each image came from, so that a source can be removed later if its license turns out to be wrong.
7. **Train** on Colab, and score on the same Open Shelves test photos as BF-02.

Augmentation such as blur, glare and rotation is applied during training, never saved into the dataset.
