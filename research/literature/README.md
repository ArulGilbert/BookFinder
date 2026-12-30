# Literature notes

Reviewed at overview level on 2026-12-30.

| Source | Relevance | Depth |
| --- | --- | --- |
| Llabrés et al., [Image-text matching for large-scale book collections](https://arxiv.org/abs/2407.19812), 2024 | Library Dataset. SAM segmentation, commercial OCR, then CLIP with Hungarian matching or BERT. Both beat its fuzzy baseline. Hungarian matching becomes impractical for the 2.3M-title list, but BookFinder's wishlists are tiny by comparison | Main sections searched |
| [An Accurate Book Spine Detection Network Based on Improved Oriented R-CNN](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11679322/), Sensors, 2024 | Oriented boxes for tilted spines; reports 90.22% mAP on its own dataset | Search summary only |
| [RF-DETR](https://arxiv.org/abs/2511.09554) | Detection and segmentation candidate | Project README |
| Zhou et al., [Library on-shelf book segmentation and recognition](https://doi.org/10.1016/j.ipm.2022.103101), 2022 | Spine segmentation and recognition | Citation only |

**Takeaway:** the library paper matches against large catalogues. BookFinder matches many visible books against a small wishlist, where most books should match nothing. Handling "no match" well matters more than scale, so its results do not transfer directly.

Oriented boxes are a middle ground between plain boxes and full masks, and are worth considering in BF-04 and BF-09.
