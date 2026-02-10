import fitz  # PyMuPDF


def get_pdf_toc_entries(pdf_path: str):
    """
    Returns list of entries: [{"level": 1, "title": "...", "page": 12}, ...]
    Uses PDF bookmarks (TOC). Page numbers are 1-based.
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


def build_topic_ranges(toc_entries, min_level=2):
    """
    Build topic page ranges from TOC entries.
    IMPORTANT: Many PDFs have multiple bookmarks on the same page.
    We find the next entry whose page is STRICTLY greater to set the end.
    """
    if not toc_entries:
        return []

    # keep only chosen levels
    filtered = [e for e in toc_entries if e["level"] >= min_level]
    if not filtered:
        return []

    topics = []
    n = len(filtered)

    for i, e in enumerate(filtered):
        start = int(e["page"])

        # Find the next TOC entry that actually moves forward in pages
        end = 10**9
        for j in range(i + 1, n):
            nxt = int(filtered[j]["page"])
            if nxt > start:
                end = nxt - 1
                break

        topics.append(
            {
                "idx": i + 1,
                "title": e["title"],
                "level": e["level"],
                "start": start,
                "end": end,
            }
        )

    return topics
