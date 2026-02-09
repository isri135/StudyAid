import re
from pathlib import Path
import fitz  # PyMuPDF


# ---------- 1) PDF TOC (bookmarks) approach ----------

def get_pdf_toc(pdf_path: str):
    """
    Returns list of entries: [{"level": 1, "title": "...", "page": 12}, ...]
    If the PDF has no bookmarks/TOC, returns [].
    """
    doc = fitz.open(pdf_path)
    toc = doc.get_toc(simple=True)  # [[level, title, page], ...]
    doc.close()

    entries = []
    for item in toc:
        if len(item) != 3:
            continue
        level, title, page = item
        title = (title or "").strip()
        if title and page:
            entries.append({"level": int(level), "title": title, "page": int(page)})
    return entries


def print_toc(entries):
    if not entries:
        print("No TOC entries found.")
        return

    print("\n=== TABLE OF CONTENTS ===\n")
    for e in entries:
        indent = "  " * (e["level"] - 1)
        # Example: "    1.2 Gradient Descent .......... p34"
        print(f"{indent}{e['title']}  (p{e['page']})")


# ---------- 2) Fallback heading detection from extracted text ----------

CHAPTER_RE = re.compile(r"^\s*(chapter\s+\d+.*)$", re.IGNORECASE)
TOPIC_RE = re.compile(r"^\s*(\d+(\.\d+)+)\s+(.+)$")   # 1.2 Something, 2.3.4 Something


def extract_pdf_pages(pdf_path: str):
    """
    Extract text page-by-page: [{"page": 1, "text": "..."}, ...]
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(str(pdf_path))
    pages = []
    for i in range(doc.page_count):
        text = doc.load_page(i).get_text("text")
        pages.append({"page": i + 1, "text": text})
    doc.close()
    return pages


def detect_headings_from_pages(pages):
    """
    Returns list like TOC entries: [{"level": 1/2, "title": "...", "page": N}, ...]
    Level 1: Chapter headings
    Level 2: Numbered headings like 1.2, 2.3.4
    """
    entries = []
    seen = set()

    for p in pages:
        for line in p["text"].splitlines():
            line = line.strip()
            if not line:
                continue

            # Chapter headings
            if CHAPTER_RE.match(line):
                title = re.sub(r"\s+", " ", line)
                key = (1, title.lower(), p["page"])
                if key not in seen:
                    seen.add(key)
                    entries.append({"level": 1, "title": title, "page": p["page"]})
                continue

            # Numbered topics
            m = TOPIC_RE.match(line)
            if m:
                num = m.group(1)
                name = m.group(3).strip()
                title = f"{num} {name}"
                title = re.sub(r"\s+", " ", title)
                key = (2, title.lower(), p["page"])
                if key not in seen:
                    seen.add(key)
                    entries.append({"level": 2, "title": title, "page": p["page"]})

    return entries


# ---------- Main runner ----------

if __name__ == "__main__":
    pdf_file = "data/raw/Textbook.pdf"

    # 1) Try PDF bookmarks/TOC first
    toc_entries = get_pdf_toc(pdf_file)

    if toc_entries:
        print_toc(toc_entries)
    else:
        print("No PDF bookmarks/TOC found. Falling back to heading detection...\n")
        pages = extract_pdf_pages(pdf_file)
        detected = detect_headings_from_pages(pages)

        if not detected:
            print("Could not detect headings. This PDF may be scanned or has unusual formatting.")
        else:
            print_toc(detected)
