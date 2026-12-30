# BookFinder

BookFinder is a planned open-source, camera-based app that helps readers find books from their personal wishlists on the shelves of libraries, bookstores and book fairs.

> **Status: early research.** There is no application yet. The first two experiments are done, and you can reproduce them.

## Vision

**Never miss a book you've been looking for just because you couldn't spot its spine on a crowded bookshelf.**

Point your phone camera at a bookshelf. BookFinder will identify the individual books, compare them with your wishlist, and highlight any potential matches.

Principles guiding the project:

- **Finding over cataloguing.** The goal is to find the books you want, not to build an elaborate catalogue.
- **A possible match is better than a missed match.** Uncertain matches are shown, and you confirm or dismiss them.
- **Offline first.** Scanning and wishlist matching must work without an internet connection.
- **Local first.** Your wishlist and scan history are stored on your device.

## Current status

- [x] Product requirements approved (v0.2)
- [x] Repository structure and research plan
- [x] Dataset inspection and classical detection baseline
- [ ] Detection, OCR, matching and tracking research
- [ ] End-to-end recognition pipeline
- [ ] Progressive Web App

See the [roadmap](docs/ROADMAP.md) for details.

## Setup

On Windows with Python 3.12:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 core
.\.venv-core\Scripts\python.exe -m pytest
```

See [requirements/README.md](requirements/README.md) for a new laptop, GPU or Colab.

## Documentation

| Document | Contents |
| --- | --- |
| [PRD](docs/PRD.md) | Approved product requirements |
| [Architecture](docs/ARCHITECTURE.md) | Proposed components, interfaces and data flow |
| [Technical decisions](docs/TECHNICAL_DECISIONS.md) | Decision log |
| [Roadmap](docs/ROADMAP.md) | Milestones and next tasks |
| [Experiments](docs/EXPERIMENTS.md) | Experiment register, BF-01 to BF-33 |
| [Experiment setup](docs/EXPERIMENT_SETUP.md) | Environments, configuration and compute plan |
| [Benchmark protocol](benchmarks/README.md) | Splits, metrics and reporting rules |
| [Datasets and licenses](docs/DATASETS_AND_LICENSES.md) | License register |
| [Open questions](docs/OPEN_QUESTIONS.md) | Unresolved decisions |
| [Session handoff](docs/SESSION_HANDOFF.md) | Where work stopped and what comes next |

## Repository layout

| Folder | Purpose |
| --- | --- |
| `research/` | Literature notes and comparisons |
| `experiments/` | Isolated experiments, by area |
| `benchmarks/` | Evaluation protocol and tooling |
| `src/` | Recognition components selected from experiments |
| `datasets/`, `models/` | Instructions only; data and weights are not committed |
| `tests/` | Automated tests |
| `app/` | The future web application |

## License

Apache 2.0 is the preferred license, subject to the licenses of the dependencies, models and assets eventually used. No license file has been added yet.
