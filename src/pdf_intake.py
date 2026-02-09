import fitz  # PyMuPDF
from pathlib import Path

def extract_pdf_text(pdf_path: str) -> str:
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(str(pdf_path))
    print("Pages in PDF:", doc.page_count)

    all_text = []
    empty_pages = []

    for i in range(doc.page_count):
        page = doc.load_page(i)
        text = page.get_text("text")  # text extraction (works for digital PDFs)

        if not text.strip():
            empty_pages.append(i + 1)

        all_text.append(f"\n--- Page {i + 1} ---\n{text}")

    doc.close()

    if empty_pages:
        print("WARNING: No selectable text found on pages:", empty_pages)
        print("This usually means those pages are scanned images and need OCR.")

    return "".join(all_text)

if __name__ == "__main__":
    pdf_file = "data/raw/Textbook.pdf"
    text = extract_pdf_text(pdf_file)

    Path("outputs").mkdir(exist_ok=True)
    out_file = Path("outputs/extracted_text.txt")
    out_file.write_text(text, encoding="utf-8")

    print(f"Saved: {out_file}")
