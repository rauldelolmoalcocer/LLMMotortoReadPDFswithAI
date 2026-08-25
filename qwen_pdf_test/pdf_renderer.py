from pathlib import Path

import fitz
from PIL import Image


def open_pdf(pdf_path: Path) -> fitz.Document:
    return fitz.open(str(pdf_path))


def render_page(doc: fitz.Document, page_index: int, zoom: float = 2.0) -> Image.Image:
    page = doc[page_index]
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
