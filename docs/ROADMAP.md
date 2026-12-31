# Roadmap

Updated 2026-12-31. Phases end when their exit criteria are met; no dates are set.

| Phase | Scope | Exit criteria | Status |
| --- | --- | --- | --- |
| 0. Repository preparation | Structure, documentation, registers, research plan | Developer approves the plan | **Done** |
| 1. Dataset and baseline | BF-01, BF-02, fixed splits, visualizations, benchmark tooling | Splits frozen; BF-02 evaluated with failure cases | **Done** |
| 2. Detection research | BF-03 to BF-07, BF-28 | Detection approach recommended with evidence | Not started |
| 3. OCR and matching | BF-08 to BF-15, BF-17 to BF-21 | OCR engine and matching method recommended | **In progress**: BF-13 early look and BF-17 done |
| 4. Tracking | BF-16, BF-22 to BF-27 | Track stability and duplicate alerts measured on video | Not started |
| 5. End-to-end pipeline | BF-29 | One command produces annotated images and JSON; holdout evaluated | Not started |
| 6. Application | PWA architecture, data model, inference interface, wishlist, photo scanning, results | Photo scanning works in the app | Not started |
| 7. Live scanning and offline | BF-30, BF-31, camera, track IDs, notifications | Verified in airplane mode on real devices | Not started |
| 8. Optimization and release | BF-32, BF-33, license review, installation, documentation | Developer approves the release | Not started |

A small browser spike from BF-30 is recommended during Phase 2, because it tests the riskiest assumption cheaply.

## Next tasks

1. Developer: download the chosen Roboflow datasets and confirm their licenses, as described in [data preparation](DATA_PREPARATION.md).
2. BF-18: add author evidence to matching. Runs on the laptop.
3. BF-03: inspect, merge and split the downloads, then prepare a Colab notebook that fine-tunes RF-DETR Nano. Score it on the same test split as BF-02.
4. Join detector, OCR and matching in one script for a first complete test.

## Blockers

- No dataset is cleared for training a detector we can release (OQ-5). BF-03 can still be prototyped locally on Open Shelves, but those weights must not be released.

## Main risks

| Risk | Response |
| --- | --- |
| Models too large or slow for phone browsers | Early spike; small detector; quantization; native option |
| Spine text too small, stylized or rotated for OCR | Measure by spine width; guide the user to move closer; combine frames |
| High recall causes too many false alerts | Report recall together with false alerts per scan |
| Data licenses block release | Own photos; register check before use |
| Results do not generalize beyond one library | Holdout from different places and phones |
| 33 experiments delay a usable product | Stop early when a simple option is good enough, and record why |
