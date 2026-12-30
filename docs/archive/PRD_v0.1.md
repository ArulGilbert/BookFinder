# BookFinder — Product Requirements Document

**Version:** 0.1  
**Status:** Initial draft — under review  
**Project type:** Open-source software  
**Proposed license:** Apache 2.0 (subject to dependency and model licenses)

## 1. Product vision

BookFinder is an intelligent, camera-based book discovery application that helps readers find books from their personal wishlists in libraries, bookstores and book fairs.

Users can scan bookshelves using their phone cameras. The application identifies individual books using computer vision, text detection, OCR and barcode/ISBN recognition, then compares the extracted information against the user's wishlist.

When a potential match is found, the application alerts the user and highlights the corresponding book.

The primary goal is simple:

**Never miss a book you've been looking for just because you couldn't spot its spine on a crowded bookshelf.**

## 2. Problem statement

Libraries and book fairs often contain hundreds or thousands of books arranged closely together. Only the spines are visible, making it difficult to identify individual titles.

Readers may spend considerable time manually inspecting shelves and still miss books they specifically wanted to find.

Existing book cataloguing applications generally help users organize books they already know about. BookFinder focuses on discovering wishlist books in physical environments.

## 3. Target users

- Readers maintaining personal book wishlists.
- Library visitors.
- Book fair visitors.
- Book collectors.
- People searching for specific editions or translations.

The application should eventually be accessible to anyone.

## 4. Core product requirements

### 4.1 User accounts and wishlist

Users should be able to create and maintain personal wishlists.

Supported book-entry methods:

- Search by title and author.
- Scan book covers.
- Enter ISBN.
- Add books manually.
- Import existing lists where supported.

Each wishlist entry can contain:

- Title.
- Author.
- Genre.
- Personal notes.
- Reason for wanting to read the book.
- Priority.
- Optional edition or publisher preferences.
- Optional ISBN.
- Optional reference image.

Some fields are optional.

The application must support offline access to locally stored wishlist information.

### 4.2 Book scanning

The application should support two scanning methods:

**Photograph-based scanning**
- Capture a photograph of a bookshelf.
- Identify individual book spines.
- Extract text.
- Recognize multiple books in one image.
- Match recognized books against the wishlist.
- Display results with bounding boxes.

**Continuous camera scanning**
- Process a live camera stream.
- Detect individual book spines.
- Perform text recognition.
- Maintain detection tracks across consecutive frames.
- Aggregate recognition confidence.
- Highlight potential wishlist matches in real time.

### 4.3 Computer vision pipeline

The recognition pipeline should combine:

1. Book spine detection.
2. Perspective and orientation correction.
3. Text-region detection.
4. OCR.
5. Barcode/ISBN recognition where available.
6. Multiple-frame observation aggregation.
7. Wishlist matching.

The system should be designed to support replaceable models and independently testable components.

### 4.4 Detection tracking

The same book may appear across multiple consecutive frames.

The application must maintain a persistent detection track instead of treating each frame as a new book.

Each track should maintain:

- Track identifier.
- Bounding box.
- Frame observations.
- Extracted text.
- OCR confidence.
- Recognition history.
- Wishlist match candidates.
- Aggregated confidence.

The tracking system should prevent duplicate alerts for the same physical book during one scanning session.

### 4.5 Book matching

Recognized titles must be compared against the user's local wishlist.

Matching should consider:

- Exact title matches.
- Partial title matches.
- OCR errors.
- Author names.
- Alternative spellings.
- Optional ISBN.
- Edition preferences.

A distinction must be maintained between OCR confidence and book-identification confidence.

Uncertain matches should still be surfaced to the user as possible matches rather than silently discarded.

Users should be able to verify or dismiss these suggestions.

### 4.6 Match notifications

When a potential wishlist match is identified:

- Alert the user.
- Highlight the corresponding book with a bounding box.
- Display the recognized title.
- Show the matching wishlist entry.
- Display personal notes and relevant information.
- Show confidence or match certainty.
- Allow manual confirmation or dismissal.

Multiple matches must be supported within one scanning session.

### 4.7 Scan results

After a scanning session, users should be able to review a summary of identified wishlist matches.

The summary should contain:

- Book title.
- Recognized author, where available.
- Captured image or crop.
- Match confidence.
- User verification status.

The application should avoid storing entire videos by default. Retaining selected frames and their detection metadata is the preferred initial approach.

### 4.8 Book discovery and wishlist management

When a book is found, users should be able to:

- Mark it as found.
- View their personal notes.
- Dismiss the match.
- Mark it as purchased.
- Mark it as borrowed.
- Remove it from their wishlist.

The application may periodically ask whether a previously found book was purchased.

Finding a book must not automatically remove it from the wishlist.

### 4.9 Offline operation

Offline capability is a core requirement.

The following must work without internet:

- Accessing the local wishlist.
- Capturing images.
- Running supported recognition models.
- Matching books against the local wishlist.
- Displaying results.
- Saving scan history locally.

External APIs must not be required for the primary recognition and matching pipeline.

### 4.10 Book metadata

External book databases may optionally help users populate their wishlists.

They are not required for recognizing and matching books against an existing wishlist.

Potential integrations include Google Books and Open Library.

The application should remain functional if these services are unavailable.

### 4.11 Location and bookstore information

Future functionality may allow users to associate scans with a bookstore, library or book fair.

Initial implementation can support manual store tagging.

Detailed indoor shelf localization is postponed.

### 4.12 Synchronization

Future versions may support account-based synchronization of wishlists and scan information across multiple devices.

Synchronization is not an initial MVP priority.

## 5. Proposed platform strategy

### Phase 1 — Progressive Web Application

- Installable web application.
- Wishlist management.
- Photograph-based scanning.
- Initial computer vision pipeline.
- Offline local storage.
- Scan result interface.

### Phase 2 — Advanced scanning

- Live camera scanning.
- Multi-frame tracking.
- Real-time bounding boxes.
- Multiple simultaneous matches.
- Performance optimization.

### Phase 3 — Native mobile application

- Android and iOS support.
- On-device model inference.
- Improved camera integration.
- Advanced offline capabilities.

The final choice of mobile framework and model runtime will be determined during technical research.

## 6. AI and computer vision research

Areas to investigate:

- Book spine detection models.
- Object detection and segmentation.
- Perspective correction.
- Text detection and recognition.
- Vertical text recognition.
- Barcode and ISBN detection.
- Multi-object tracking.
- Multi-frame OCR aggregation.
- Fuzzy text matching.
- On-device model optimization.
- Multilingual recognition.

Open-source pretrained models should be evaluated before deciding whether fine-tuning is necessary.

## 7. Non-functional requirements

- Offline-first architecture.
- Responsive user interface.
- Efficient inference on consumer smartphones.
- Modular and replaceable recognition components.
- Local-first storage.
- User privacy.
- Reliable detection tracking.
- Extensible language support.
- Reproducible development and model evaluation.

## 8. MVP scope

The initial MVP should focus on:

1. Wishlist creation and management.
2. Photograph-based bookshelf scanning.
3. Individual book spine detection.
4. Text detection and OCR.
5. Basic barcode/ISBN recognition where feasible.
6. Local wishlist matching.
7. Multiple-book recognition.
8. Confidence-based potential matches.
9. Bounding-box visualization.
10. Scan summary.
11. Offline operation.

Continuous live scanning can follow once the photograph-based pipeline is validated.

## 9. Future features

- Real-time scanning.
- Advanced multi-frame tracking.
- On-device optimized models.
- Multilingual book recognition.
- Native mobile applications.
- Wishlist synchronization.
- Bookstore and library tagging.
- Indoor shelf localization.
- Video replay with bounding-box overlays.
- Advanced edition recognition.

## 10. Success criteria

The project should be evaluated using a real-world test dataset containing:

- Different book sizes.
- Closely packed books.
- Partially obscured spines.
- Vertical and horizontal titles.
- Different fonts and languages.
- Poor lighting.
- Tilted books.
- Similar titles.
- OCR errors.

Important metrics:

- Book spine detection precision and recall.
- OCR character and word error rates.
- Wishlist matching precision and recall.
- False-negative rate.
- Duplicate detection rate.
- Inference latency.
- Battery and memory consumption.

A particularly important metric is wishlist matching recall: we want to minimize the number of wishlist books that the application misses.

## 11. Constraints

- Development should be achievable using consumer hardware.
- Initial development should prioritize web technologies.
- Training and experimentation should use local hardware or accessible cloud GPUs where appropriate.
- The project should remain open-source.
- Model and dataset licensing must be respected.
- External APIs must not be critical dependencies.

## 12. Decisions and deferred questions

### Decisions made

- Support both photographs and live camera scanning.
- Maintain detection tracks across multiple frames.
- Combine OCR observations across frames.
- Surface uncertain matches rather than hiding them.
- Use local wishlist matching.
- Keep external book APIs optional.
- Prioritize offline operation.
- Begin with a PWA.
- Develop native mobile applications later.
- Use Apache 2.0 as the proposed application license.

### Deferred decisions

- Exact detection architecture.
- OCR engine selection.
- Tracking algorithm.
- Database and backend selection.
- Mobile framework.
- On-device inference runtime.
- Model training and fine-tuning strategy.
- Performance targets for supported devices.
- Exact dataset and evaluation methodology.

## 13. Guiding principle

BookFinder should prioritize finding the books the user wants, not building an elaborate book catalogue.

A possible match is better than a missed match. The user should remain in control of confirming discoveries.

**End of PRD v0.1**
