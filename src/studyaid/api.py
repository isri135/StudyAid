from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil

from .pdf_io import extract_pdf_pages
from .definitions import extract_definition_cards
from .toc import get_pdf_toc_entries, build_topic_ranges

app = FastAPI(title="StudyAid API")

# Allow React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("data/processed/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Simple in-memory store (fine for MVP)
STATE = {"pdf_path": None, "topics": None, "cards": None}


@app.post("/upload")
async def upload_pdf(pdf: UploadFile = File(...)):
    if not pdf.filename.lower().endswith(".pdf"):
        return {"error": "Please upload a PDF file."}

    out_path = UPLOAD_DIR / pdf.filename
    with out_path.open("wb") as f:
        shutil.copyfileobj(pdf.file, f)

    pdf_path = str(out_path)

    # build topics + cards
    toc = get_pdf_toc_entries(pdf_path)
    topics = build_topic_ranges(toc, min_level=2) if toc else []

    pages = extract_pdf_pages(pdf_path)
    cards = extract_definition_cards(pages)

    # store
    STATE["pdf_path"] = pdf_path
    STATE["topics"] = topics
    STATE["cards"] = [c.__dict__ for c in cards]  # dataclass -> dict

    return {
        "pdf": pdf.filename,
        "topicCount": len(topics),
        "cardCount": len(cards),
    }


@app.get("/topics")
def get_topics():
    if not STATE["topics"]:
        return {"topics": []}
    return {"topics": STATE["topics"]}


@app.get("/cards")
def get_cards(topic_idx: int):
    if not STATE["cards"] or not STATE["topics"]:
        return {"cards": []}

    # topic_idx is 1-based from build_topic_ranges
    topic = next((t for t in STATE["topics"] if t["idx"] == topic_idx), None)
    if not topic:
        return {"cards": []}

    start, end = topic["start"], topic["end"]
    cards = [
        c for c in STATE["cards"]
        if c.get("source_page") is not None and start <= c["source_page"] <= end
    ]
    return {"topic": topic, "cards": cards}
