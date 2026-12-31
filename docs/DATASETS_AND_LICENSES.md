# Dataset, model and asset license register

Checked 2026-12-30. This is an engineering record, not legal advice.

## Do licenses matter for a personal project?

Yes. Copyright and license terms apply to personal projects too. What changes is which terms are easy to meet:

| What we do | CC BY, MIT, Apache | Non-commercial (NC) | No license or unclear |
| --- | --- | --- | --- |
| Try it privately on our own computer | Fine | Allowed by the license | Not clearly allowed; low practical risk, but ask the owner |
| Put the images in our GitHub repository | Fine with credit | Only under the same limits | **No** |
| Release a model trained on it as Apache 2.0 | Fine with credit | **No**: Apache allows commercial use | **No** |

BookFinder is a public, Apache-licensed project, so the last two rows matter. Working rule:

- **Experiments and evaluation:** permissive and non-commercial data, kept local.
- **Any model we release:** only data that allows it. Record what each model was trained on from the start, because it cannot be untangled later.

## In use, local evaluation only

None of these files are in Git.

| Name | License evidence | Use | Must not |
| --- | --- | --- | --- |
| [Open Shelves v8](https://zenodo.org/records/10885753) | Conflicting: CC BY-NC-SA 4.0 on [GitHub](https://github.com/capjamesg/open-shelves), CC BY-NC 4.0 on Zenodo, CC BY 4.0 inside the download. Strictest applied | Detection evaluation | Ship models trained on it, or redistribute |
| [ShelfAura](https://zenodo.org/records/19135523) | CC BY 4.0, but contains at least one watermarked stock photo, so the publisher may not hold the rights | OCR evaluation | Train released models, or redistribute |
| [Library Dataset](https://github.com/llabres/library-dataset) | Repository is MIT; coverage of the photos and OCR output is unstated | Matching, OCR stress test | Train released models or redistribute, until the authors confirm. Cite [arXiv:2407.19812](https://arxiv.org/abs/2407.19812) |
| [book-spine-ocr](https://huggingface.co/datasets/quist99/book-spine-ocr), validation and test parts | **No license, source or language stated.** Checked 2026-12-30 | OCR evaluation, private and local only; approved by the developer as useful | Train released models, or redistribute, until the owner grants a license |

Details are in the [BF-01 record](../experiments/detection/bf01_dataset_inspection/README.md).

## Candidates

Reviewed by the developer on 2026-12-30. "Looks good" is about the pictures; licenses still need confirming on each page, because Roboflow blocks automated access and our details come from search results.

**Detector training: chosen to download**

| Dataset | What we know | Still to confirm |
| --- | --- | --- |
| [leo-ueno/book-spine-segmentation](https://universe.roboflow.com/leo-ueno/book-spine-segmentation) | Looks good. About 193 images; reported as CC BY 4.0 | License |
| [book-detection/book-spine-detection-p2](https://universe.roboflow.com/book-detection/book-spine-detection-p2) | Looks very good: flat, in boxes and small groups. Reported as CC BY 4.0 | License, image count, outlines or boxes |
| [bookspine-fxfsx/book_spine_detection](https://universe.roboflow.com/bookspine-fxfsx/book_spine_detection) | Looks good | **License unknown** |

**Detector training: worth a look**

| Dataset | What we know | Still to confirm |
| --- | --- | --- |
| [harald-varner/book-spine-instance-segmentation](https://universe.roboflow.com/harald-varner-xv5u7/book-spine-instance-segmentation) | About 1,463 images, class "book spine"; reported as CC BY 4.0 | License, how many are augmented copies |
| [books-26cz6/book-spline-detection](https://universe.roboflow.com/books-26cz6/book-spline-detection) | About 1,421 images; reported as CC BY 4.0 | Same; may copy another project |
| [cnu-hmlab/book-spine-dataset-library](https://universe.roboflow.com/cnu-hmlab-syko-and-ash/book-spine-dataset-library) | Several languages, which is fine for the detector. Reported as CC BY 4.0 | License |
| [shelflove/bookshelf-recognition](https://universe.roboflow.com/shelflove/bookshelf-recognition/model/1) | Looks good, mostly other languages. Reported as MIT | License |

**OCR**

| Dataset | What we know | Still to confirm |
| --- | --- | --- |
| [quist99/book-spine-ocr](https://huggingface.co/datasets/quist99/book-spine-ocr) | 2,730 single spines with title, author and call number, mostly English. In use for evaluation | **No license.** Ask the owner before training on it |

**Set aside**

| Dataset | Reason |
| --- | --- |
| [IEEE DataPort spine dataset](https://ieee-dataport.org/documents/shelf-book-spine-dataset-instance-segmentation) | No subscription |
| [ZhangTT04/book-spine-dataset](https://github.com/ZhangTT04/book-spine-dataset) | Chinese books and no license. Could still help the detector if the owner adds a license |
| art-processors/book-spines-test-2 | No images available |
| [BookSpineDataset](https://github.com/wyn2282145606-crypto/BookSpineDataset) | Non-commercial academic license. 1,505 photos from a Shanghai library, [2.1 GB zip](https://github.com/wyn2282145606-crypto/BookSpineDataset/releases/download/v1.0/BookSpineDataset_v1.0.zip) |
| [Public-AR-Booksearch](https://github.com/M-Schrapel/Public-AR-Booksearch) | Mostly German books and no outlines described. README says MIT; images are on [Google Drive](https://drive.google.com/file/d/1ORzsnQ9cH193VQWvrV8S2hC-qPxRQSvA/view) |

Not useful: vectorFox/bookshelf-dataset (12 photos, book centres only, contradictory terms) and ybli/yolo-library-bookshelf-book-detection (a link to a paid download site).

## Our own photos

Still the safest source for training and final testing, because the rights are clear (OQ-5).

## Models and weights

| Name | Code license | Weights license | Approval |
| --- | --- | --- | --- |
| RF-DETR Nano, Small, Medium, Large | Apache-2.0 | Apache-2.0, per [README](https://github.com/roboflow/rf-detr) | **Candidate** |
| RF-DETR-Seg, Nano to 2XLarge | Apache-2.0 | Apache-2.0, per README | **Candidate** |
| RF-DETR Atto, Femto, Pico, XL, 2XL (`rfdetr[plus]`) | — | **PML 1.0**; commercial self-hosting needs a paid add-on | **Restricted** |
| [RT-DETR](https://github.com/lyuwenyu/RT-DETR) | Apache-2.0 | Not separately verified | Candidate |
| [D-FINE](https://github.com/Peterande/D-FINE) | Apache-2.0 | Not separately verified | Candidate |
| [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX) | Apache-2.0 | Not separately verified | Candidate |
| [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) | **AGPL-3.0** | AGPL-3.0, per RF-DETR's comparison table | **Restricted** (OQ-7) |
| [SAM 2](https://github.com/facebookresearch/sam2) | Apache-2.0 | Apache-2.0, per README | Candidate |
| [SAM 3](https://github.com/facebookresearch/sam3) | Custom "SAM License" | Same | **Restricted** pending review |
| [PP-OCRv5 and v6](https://huggingface.co/PaddlePaddle) | Apache-2.0 | Apache-2.0, per model-card tags | **Candidate** |
| [Tesseract](https://github.com/tesseract-ocr/tesseract), `tessdata_best`, `tessdata_fast` | Apache-2.0 | Apache-2.0 repositories | **Candidate** |
| [EasyOCR](https://github.com/JaidedAI/EasyOCR) | Apache-2.0 | Not separately verified | Candidate |

Pretrained weights were trained on third-party images. Their release license does not settle every question about that training data; review it again before release.

## Libraries

| Name | License | Note |
| --- | --- | --- |
| OpenCV, ONNX Runtime, RapidFuzz, supervision, zxing-cpp, jiwer | Apache-2.0 or MIT | Compatible |
| [trackers](https://github.com/roboflow/trackers) | Apache-2.0 | Clean-room SORT, ByteTrack, OC-SORT, BoT-SORT and others |
| [ByteTrack](https://github.com/FoundationVision/ByteTrack) original | MIT | Last push 2024-06-19; `trackers` is maintained |
| [deep_sort](https://github.com/nwojke/deep_sort) original | **GPL-3.0** | Must not be copied into this project (OQ-8) |
| onnxruntime-web, onnxruntime-react-native, zxing-wasm | MIT | Compatible |
| tesseract.js, @paddleocr/paddleocr-js | Apache-2.0 | Compatible |

## Fonts, images and synthetic assets

None yet. Every font, texture and cover used in BF-28 must be added here first. Real cover art is normally copyrighted and must not be used by default.
