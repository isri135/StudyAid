from pathlib import Path
import fitz  # PyMuPDF


def extract_pdf_pages(pdf_path: str):
    """
    Extract text page-by-page: [{"page": 1, "text": "..."}, ...]
    Digital PDFs only (no OCR).
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path.resolve()}")

    doc = fitz.open(str(pdf_path))
    pages = []
    for i in range(doc.page_count):
        text = doc.load_page(i).get_text("text")
        pages.append({"page": i + 1, "text": text})
    doc.close()
    return pages
