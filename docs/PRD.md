# BookFinder — Product Requirements Document

**Version:** 0.2
**Status:** Approved requirements
**Updated:** 2026-12-30
**Project type:** Open-source software
**Preferred license:** Apache 2.0, subject to dependency, model and asset compatibility

Version 0.2 merges PRD v0.1 with the product sections of the master project instructions. The original is kept unchanged in [archive/PRD_v0.1.md](archive/PRD_v0.1.md). Points where the two sources differ are marked **(OQ-n)** and tracked in [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).

## 1. Vision

BookFinder is a camera-based book discovery application. It helps people find books from their personal wishlist on crowded shelves in bookstores, libraries, book fairs, personal collections and other physical collections.

The user points a phone camera at a bookshelf. The system detects individual spines, extracts text, identifies likely books, compares them with the wishlist and highlights potential matches.

**Never miss a book you've been looking for just because you couldn't spot its spine on a crowded bookshelf.**

**Guiding principle:** it is better to show a possible match for the user to verify than to silently miss a book they wanted. BookFinder prioritizes finding wanted books over building an elaborate catalogue, and the user stays in control of confirming discoveries.

The long-term goal is a reliable, offline-capable, multilingual system that runs efficiently on ordinary smartphones.

## 2. Problem

Libraries and book fairs hold hundreds or thousands of closely packed books with only the spines visible. Readers spend a long time inspecting shelves and still miss books they wanted. Existing cataloguing apps mostly organize books people already know about; BookFinder finds wishlist books in physical places.

## 3. Target users

- People maintaining personal reading wishlists.
- Library, bookstore and book fair visitors.
- Collectors and researchers.
- People looking for specific editions or translations.

The application should eventually be available for anyone to use.

## 4. Requirements

### 4.1 Wishlist management

Users can create and maintain a personal wishlist No user account is needed in the MVP. Books can be added by:

1. Title or author search.
2. Scanning a book cover.
3. ISBN entry or barcode scanning.
4. Manual entry.
5. Importing an existing list, where feasible.

Fields, not all mandatory: title, author, ISBN, publisher or edition preference, genre, personal notes, reason for wanting the book, priority, reference cover image, additional metadata.

- The local wishlist must be available offline and must be sufficient for offline matching.
- External metadata services (for example Google Books or Open Library) may assist wishlist creation. They must never be required for recognition or matching, and the app must keep working when they are unavailable.

### 4.2 Scanning modes

Both modes are required. Implementation may be staged.

**Photo scanning**

- Capture or select a bookshelf photograph.
- Detect multiple spines, extract text and compare the books with the wishlist.
- Show detected books and possible matches with bounding boxes.

**Live camera scanning**

- Continuous camera feed with real-time or near-real-time detection.
- Bounding boxes and labels.
- Persistent track IDs for physical books across frames.
- Confidence aggregated across frames.
- Duplicate-alert prevention.
- Match notifications.
- The user can inspect uncertain matches.

### 4.3 Recognition pipeline

1. Image acquisition.
2. Image preprocessing.
3. Book-spine detection.
4. Spine segmentation or boundary refinement.
5. Perspective and orientation correction.
6. Spine crop extraction.
7. Text detection.
8. OCR.
9. Text normalization.
10. Book identity matching.
11. Confidence aggregation.
12. Multi-frame tracking.
13. Wishlist match notification.

Barcode/ISBN recognition is combined with this pipeline where a code is visible. Components must be independently replaceable, testable and benchmarkable. OCR, detection, matching and tracking must not be tightly coupled.

### 4.4 Matching

- Exact, partial and approximate title matching.
- Author matching, and combined title and author matching.
- Tolerance of OCR errors and alternative spellings.
- ISBN recognition where available.
- Optional edition preferences.
- Multiple wishlist matches in one image.
- Uncertain matches shown with confidence indicators, never silently discarded.

Four confidence values are kept separate and never merged into one unexplained number:

- Detection confidence.
- OCR confidence.
- Book identity confidence.
- Wishlist match confidence.

Global assignment is to be investigated for cases where several books and wishlist entries compete.

### 4.5 Tracking

A physical book visible in consecutive frames keeps one persistent track ID. Each track maintains its identifier, bounding box, frame observations, extracted text, OCR confidence, recognition history, wishlist match candidates and aggregated confidence.

The system must:

- Aggregate observations and improve text confidence over time.
- Avoid duplicate alerts for one physical book in a scanning session.
- Handle temporary occlusion, camera movement, and books leaving and re-entering the frame.

Simple association must be evaluated before more complicated tracking frameworks.

### 4.6 Match handling

When a possible match is found:

- Notify the user and draw a bounding box around the book.
- Show the recognized title, and author when available.
- Show the matching wishlist entry, with personal notes and reason for wanting the book.
- Show match confidence and supporting information.
- Let the user confirm or dismiss the match.
- Let the user mark the book as found.

Later, the user may mark the book as purchased, borrowed or removed from the wishlist. The app may occasionally ask whether a found book was purchased.

**A book is never removed from the wishlist automatically because it was detected or found.**

### 4.7 Scan summary and history

After a session the user can review identified matches: title, recognized author where available, captured image or crop, match confidence and verification status.

Selected frames, crops and metadata may be saved locally. Full camera video is not stored by default. Video replay with bounding boxes is deferred.

### 4.8 Offline operation

Offline operation is a core requirement. These must work without a network connection: wishlist access, image capture, image processing, detection, OCR, matching, result display and scan history. There must be no mandatory hosted inference API. 

**Staging (developer decision, 2026-12-30):** fully offline scanning is the goal and is reached step by step. The first web release may fall short of it, provided every step moves towards it.

### 4.9 Location

Optional manual store tagging or shelf labels may be supported. GPS alone cannot identify a shelf. Indoor positioning is not part of the MVP.

### 4.10 Languages

English is the initial baseline. The pipeline must be able to accommodate more languages later, including Indian languages. Language support must be validated against the actual model and language data used, not assumed from a library's general claims.

### 4.11 Synchronization

Cross-device synchronization is deferred.

## 5. Non-functional requirements

- Offline-first and local-first.
- User privacy.
- Responsive interface.
- Efficient inference on consumer smartphones.
- Modular, replaceable recognition components, testable without the UI.
- Reliable tracking.
- Extensible language support.
- Reproducible development and evaluation.

## 6. MVP scope

1. Wishlist creation and management, without accounts **(OQ-4: which entry methods)**.
2. Photo-based bookshelf scanning.
3. Individual spine detection.
4. Text detection and OCR.
5. Basic barcode/ISBN recognition where feasible.
6. Local wishlist matching.
7. Multiple-book recognition.
8. Confidence-based potential matches.
9. Bounding-box visualization.
10. Scan summary.
11. Offline operation, reached step by step (section 4.8).

Live scanning follows once the photo pipeline is validated.

## 7. Platform direction

1. **Progressive Web App:** wishlist, photo scanning, offline storage and results.
2. **Advanced scanning:** live camera, tracking, real-time boxes, multiple simultaneous matches.
3. **Native Android and iOS:** a later option, considered earlier if the PWA proves unsuitable for camera access, sustained inference, battery or memory.

## 8. Deferred features

- Video recording and replay with overlays.
- Cross-device synchronization.
- Indoor shelf localization.
- Native mobile applications.
- Multilingual recognition beyond the baseline.
- Advanced edition recognition.

## 9. Success criteria

Evaluate on real-world images covering different book sizes, closely packed books, partially hidden spines, vertical and horizontal titles, different fonts and languages, poor lighting, tilted books, similar titles and OCR errors.

Metrics are defined in [benchmarks/README.md](../benchmarks/README.md). **Wishlist matching recall matters most:** minimize the wishlist books the app misses. Numeric thresholds are set only after baselines exist.

## 10. Constraints

- Achievable on consumer hardware, with free or accessible cloud GPUs where appropriate.
- Web technologies first.
- The project remains open source.
- Model, dataset and asset licenses must be respected.
- External APIs must not be critical dependencies.

## 11. Approved decisions

1. Photo and live scanning are both required.
2. Multiple frames contribute to recognition.
3. Uncertain matches are displayed, not suppressed.
4. Detection, OCR and barcode recognition are combined where useful.
5. Wishlist entry supports search, scanning, ISBN, import where feasible, and manual entry.
6. Wishlist metadata fields are optional.
7. Personal notes appear when a match is found.
8. Edition preference is optional.
9. Users control found, purchased, borrowed and removed states.
10. Offline operation is fundamental.
11. Multiple wishlist books are detectable in one scan.
12. Live mode shows bounding boxes and labels.
13. Manual store tagging may be supported; indoor positioning is deferred.
14. The product is open source and available for anyone to use.
15. Web-first/PWA, with native mobile as a later option.
16. The CV system is researched and developed, not adopted blindly as a complete third-party system.
17. Persistent tracking across frames is required.
18. Full video recording and replay are deferred.
19. External book APIs are optional and only for wishlist creation.
20. Cross-device synchronization is deferred.
21. Apache 2.0 is the preferred license, subject to compatibility.

These may not be changed without the developer's approval.

## 12. Still undecided

Detection architecture, OCR engine, tracking algorithm, storage and any backend, mobile framework, on-device runtime, training and fine-tuning strategy, performance targets for supported devices, and the exact dataset and evaluation method. Preferred directions are recorded in [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md); none is final until supported by evidence.
