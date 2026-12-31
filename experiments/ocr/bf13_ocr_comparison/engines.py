"""OCR engines behind one interface: an RGB image in, a list of text lines with confidences out.

Each engine is imported only when used, because they live in different environments.
"""

import os
import shutil
from collections.abc import Callable

import numpy as np

Line = tuple[str, float]
Engine = Callable[[np.ndarray], list[Line]]


def paddle(size: str) -> Engine:
    from paddleocr import PaddleOCR

    model = PaddleOCR(
        text_detection_model_name=f"PP-OCRv6_{size}_det",
        text_recognition_model_name=f"PP-OCRv6_{size}_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        device="cpu",
        cpu_threads=4,
        enable_mkldnn=False,  # paddlepaddle 3.3.1 raises NotImplementedError with oneDNN on this CPU
    )

    def read(image: np.ndarray) -> list[Line]:
        page = model.predict(image[:, :, ::-1])[0]
        return [(t, float(s)) for t, s in zip(page["rec_texts"], page["rec_scores"], strict=True)]

    return read


def easyocr() -> Engine:
    import easyocr as package
    import torch

    torch.set_num_threads(4)
    model = package.Reader(["en"], gpu=False, verbose=False)
    return lambda image: [(text, float(score)) for _, text, score in model.readtext(image)]


def tesseract(mode: int) -> Engine:
    import pytesseract

    if not shutil.which("tesseract"):
        default = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if not os.path.exists(default):
            raise FileNotFoundError("Tesseract is not installed. See requirements/README.md")
        pytesseract.pytesseract.tesseract_cmd = default

    def read(image: np.ndarray) -> list[Line]:
        data = pytesseract.image_to_data(
            image, lang="eng", config=f"--psm {mode}", output_type=pytesseract.Output.DICT
        )
        return [(t, float(c) / 100) for t, c in zip(data["text"], data["conf"], strict=True) if t.strip()]

    return read


ENGINES: dict[str, Callable[[], Engine]] = {
    "paddle_small": lambda: paddle("small"),
    "paddle_tiny": lambda: paddle("tiny"),
    "easyocr": easyocr,
    "tesseract_block": lambda: tesseract(6),
    "tesseract_sparse": lambda: tesseract(11),
}
