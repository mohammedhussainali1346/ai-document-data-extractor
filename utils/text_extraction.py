"""Text extraction helpers for invoice PDFs and image files."""

from __future__ import annotations

from pathlib import Path
import shutil

import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from PIL import Image, ImageOps

SUPPORTED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
TEXT_MINIMUM = 40


def configure_ocr_tools(tesseract_path: str | Path | None = None) -> str:
    """Configure Tesseract and return the executable path in use."""
    candidates = [
        Path(tesseract_path) if tesseract_path else None,
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(shutil.which("tesseract")) if shutil.which("tesseract") else None,
    ]
    for candidate in candidates:
        if candidate and candidate.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(candidate)
            return str(candidate)
    raise FileNotFoundError("Tesseract was not found. Check the installation path or Windows PATH.")


def discover_documents(input_dir: str | Path) -> list[Path]:
    """Return supported invoice files, sorted by filename."""
    return sorted(
        (path for path in Path(input_dir).iterdir() if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS),
        key=lambda path: path.name.lower(),
    )


def ocr_image(image: Image.Image) -> str:
    """Apply light preprocessing and OCR to one invoice image."""
    prepared = ImageOps.autocontrast(ImageOps.grayscale(image.convert("RGB")))
    return pytesseract.image_to_string(prepared, config="--psm 6").strip()


def extract_image(path: str | Path) -> tuple[str, list[str]]:
    """OCR a JPG or PNG invoice."""
    with Image.open(path) as image:
        return ocr_image(image), ["tesseract_ocr"]


def extract_pdf(path: str | Path, poppler_path: str | Path | None = None) -> tuple[str, list[str]]:
    """Extract each PDF page with embedded text first, then OCR where needed."""
    page_texts: list[str] = []
    page_methods: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            embedded_text = (page.extract_text() or "").strip()
            if len(embedded_text) >= TEXT_MINIMUM:
                page_texts.append(embedded_text)
                page_methods.append("pdfplumber")
                continue
            page_image = convert_from_path(
                str(path),
                dpi=300,
                first_page=page_number,
                last_page=page_number,
                poppler_path=str(poppler_path) if poppler_path else None,
            )[0]
            page_texts.append(ocr_image(page_image))
            page_methods.append("tesseract_ocr")
    return "\n\n".join(page_texts).strip(), page_methods


def extract_document(path: str | Path, poppler_path: str | Path | None = None) -> tuple[str, list[str]]:
    """Route an invoice to PDF extraction or image OCR."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        return extract_pdf(path, poppler_path)
    if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
        return extract_image(path)
    raise ValueError(f"Unsupported input type: {path.suffix}")
