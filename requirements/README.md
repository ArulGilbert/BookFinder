# Environments

There are five separate environments because the tools need conflicting OpenCV and NumPy versions.

| Group | For | Size on disk |
| --- | --- | --- |
| `core` | Data inspection, OpenCV, matching, metrics, tests, notebooks | 0.7 GB |
| `detection` | RF-DETR | 1.2 GB |
| `tracking` | ByteTrack, BoT-SORT and others | 0.5 GB |
| `paddle` | PaddleOCR | 0.9 GB |
| `easyocr` | EasyOCR, Tesseract wrapper | 1.2 GB |

- `<group>.in` lists the main packages.
- `lock/<group>-win-py312.txt` lists every exact version, tested on Windows with Python 3.12.

Virtual environments are not committed. They contain machine-specific paths, so create them again on each computer.

## Set up a new Windows laptop

1. Install Git and the [Python install manager](https://www.python.org/downloads/), then:

   ```powershell
   py install 3.12
   git clone https://github.com/ArulGilbert/BookFinder.git
   cd BookFinder
   ```

2. Create the environments you need. Start with `core`:

   ```powershell
   powershell -ExecutionPolicy Bypass -File setup.ps1 core
   powershell -ExecutionPolicy Bypass -File setup.ps1 detection,paddle   # or: all
   ```

3. Check it, then get the data and run the experiments:

   ```powershell
   .\.venv-core\Scripts\python.exe -m pytest
   .\.venv-core\Scripts\python.exe scripts\download_datasets.py open-shelves shelfaura library-dataset book-spine-ocr
   .\.venv-core\Scripts\python.exe experiments\detection\bf01_dataset_inspection\run.py
   .\.venv-core\Scripts\python.exe experiments\detection\bf02_opencv_baseline\run.py
   ```

The first set-up of all groups downloads several gigabytes. `pip cache purge` frees the download cache afterwards.

Tesseract is a separate program and is only needed to repeat BF-13: `winget install UB-Mannheim.TesseractOCR`. PaddleOCR and EasyOCR download their models on first use.

## NVIDIA laptop

The lock files install the CPU version of PyTorch. After creating `detection`, replace it with the CUDA build that [pytorch.org](https://pytorch.org/get-started/locally/) recommends for torch 2.16.0. Not tested yet.

## Google Colab or Linux

The lock files are for Windows. Colab already has a CUDA build of PyTorch, so install only what is missing:

```bash
pip install "rfdetr[train]==1.14.2"
```

Not tested yet.

## Changing a dependency

Edit the `.in` file, install it, run the tests, then refresh the lock:

```powershell
.\.venv-core\Scripts\python.exe -m pip install -r requirements\core.in
.\.venv-core\Scripts\python.exe -m pip freeze > requirements\lock\core-win-py312.txt
```
