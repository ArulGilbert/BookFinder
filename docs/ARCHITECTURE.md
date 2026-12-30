# Architecture

**Status: proposed, 2026-12-30. Nothing is implemented.** Technology choices are in [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md).

## Overview

```mermaid
flowchart TD
    UI[Presentation layer] --> WM[Wishlist management]
    UI --> SM[Scan management]
    META[Optional metadata services] -.-> WM
    WM --> DB[(Local storage)]
    SM --> DB
    SM --> DET[Detection]
    DET --> PRE[Preprocessing and crops]
    PRE --> OCR[OCR and barcode]
    OCR --> MAT[Matching engine]
    DB --> MAT
    DET --> TRK[Tracking engine]
    OCR --> TRK
    TRK --> MAT
    MAT --> NOT[Notification manager]
    NOT --> UI
```

Photo mode skips tracking. Live mode uses it to combine observations before alerting. The metadata services are the only part allowed to need a network.

## Components

| Component | Input | Output |
| --- | --- | --- |
| Detection | Image | Spine regions with detection confidence |
| Preprocessing | Image and region | Rectified, oriented crop with its transform |
| OCR | Crop | Text lines, positions, OCR confidence |
| Barcode | Image or crop | Validated ISBN, if any |
| Matching | Text, ISBN, wishlist | Ranked candidates with identity and match confidence, plus evidence |
| Tracking | Regions and text over time | Persistent tracks |
| Notification | Matches and tracks | At most one alert per track and wishlist entry in a session |
| Storage | Wishlist, scans, crops | Local persistence |

## Rules

- Components exchange plain data and do not import each other. A pipeline module connects them.
- Recognition code never depends on the UI and runs from the command line and in tests.
- Coordinates are pixels in the original image. Regions carry a box and, optionally, a polygon.
- The four confidence values stay separate all the way to the UI.
- Low-confidence candidates are passed on and labelled, not dropped.
- Each result records the model and configuration versions that produced it.

## Proposed result format

Values are illustrative.

```json
{
  "schema_version": "0.1",
  "image": {"id": "example", "width": 4000, "height": 3000},
  "pipeline": {"detector": "name@version", "ocr": "name@version", "config": "path"},
  "books": [
    {
      "track_id": null,
      "box": [120, 340, 210, 1480],
      "polygon": null,
      "detection_confidence": 0.91,
      "text": [{"value": "EXAMPLE TITLE", "ocr_confidence": 0.78}],
      "isbn": null,
      "candidates": [
        {
          "wishlist_id": "w1",
          "identity_confidence": 0.74,
          "match_confidence": 0.70,
          "evidence": ["title_fuzzy"]
        }
      ]
    }
  ]
}
```

## Unresolved

- The research pipeline is in Python and the PWA will run in TypeScript. Pre- and post-processing must either be ported and checked against shared test cases, or built into the exported models. Decide before Phase 6.
- How identity confidence and match confidence are calculated (BF-17, BF-18, BF-27).
- The local data model, including how large models are stored on the device.
