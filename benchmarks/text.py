"""Text normalization shared by OCR and matching experiments."""

import re
import unicodedata


def normalize(text: str) -> str:
    """Lower-case, strip accents and punctuation, and collapse spaces. Keeps every script's letters."""
    text = unicodedata.normalize("NFKD", text.replace("&", " and ")).casefold()
    text = "".join(c for c in text if not unicodedata.category(c) == "Mn" or "\u0900" <= c <= "\u0dff")
    text = re.sub(r"['\u2019`]", "", text)
    kept = (c if c.isalnum() or unicodedata.category(c)[0] == "M" else " " for c in text)
    return " ".join("".join(kept).split())


def main_title(title: str) -> str:
    """The part before a subtitle. Spines often omit the subtitle."""
    head = re.split(r"\s*[:;/(\[]\s*", title.strip(), maxsplit=1)[0]
    return head if normalize(head) else title
