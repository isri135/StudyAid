import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Flashcard:
    front: str
    back: str
    source_page: Optional[int] = None


def normalize_line(s: str) -> str:
    """
    Fix common PDF extraction artifacts:
    - 'D E F I N I T I O N' -> 'DEFINITION'
    - normalize whitespace
    """
    s = s.strip()

    # Collapse spaced-out "DEFINITION"
    s = re.sub(
        r"\bD\s*E\s*F\s*I\s*N\s*I\s*T\s*I\s*O\s*N\b",
        "DEFINITION",
        s,
        flags=re.IGNORECASE,
    )

    s = re.sub(r"\s+", " ", s)
    return s


# Detect a definition heading anywhere in the line
DEF_HEADING_RE = re.compile(r"\bdefinition\b", re.IGNORECASE)

# Optional: capture "Definition 2.1 (Term)" if present
DEF_META_RE = re.compile(
    r"\bdefinition\b\s*(\d+(?:\.\d+)*)?\s*(?:\(([^)]+)\))?\s*[:.\-—]?\s*(.*)$",
    re.IGNORECASE,
)


# Stop collecting when another major heading begins
STOP_HEADING_RE = re.compile(
    r"""^\s*
    (?:\d+(?:\.\d+)*\.)?\s*          # optional leading numbering like 1.2.5.
    (Theorem|Lemma|Proposition|Corollary|Remark|Example|Examples|Proof|Exercises?|Chapter|Section|Contents|Appendix)\b
    """,
    re.IGNORECASE | re.VERBOSE
)



def extract_definition_cards(pages) -> List[Flashcard]:
    """
    Extract definition flashcards ONLY when a 'Definition' heading is present.
    Collects multi-line body until the next major heading.

    Front:
      - If term present: 'Define: <term>'
      - Else: 'Definition <number>' or 'Definition'
    """
    cards: List[Flashcard] = []
    seen = set()

    collecting = False
    current_page = None
    current_term = None
    current_number = None
    buffer: List[str] = []

    def flush():
        nonlocal collecting, current_page, current_term, current_number, buffer
        if not collecting:
            return

        body = " ".join(buffer).strip()
        body = re.sub(r"\s+", " ", body)

        # Basic quality gates
        if len(body) < 40:
            collecting = False
            current_page = None
            current_term = None
            current_number = None
            buffer = []
            return

        front = "Definition"
        if current_term:
            front = f"Define: {current_term}"
        elif current_number:
            front = f"Definition {current_number}"

        dedupe_key = (front.lower(), body[:120].lower())
        if dedupe_key not in seen:
            seen.add(dedupe_key)
            cards.append(Flashcard(front=front, back=body, source_page=current_page))

        collecting = False
        current_page = None
        current_term = None
        current_number = None
        buffer = []

    for p in pages:
        page_num = p["page"]
        lines = p["text"].splitlines()

        for raw in lines:
            line = normalize_line(raw)
            if not line:
                continue

            # End on major heading (but not if it's another Definition heading)
            if collecting and STOP_HEADING_RE.match(line) and not DEF_HEADING_RE.search(line):
                flush()

            # Start new definition block
            if DEF_HEADING_RE.search(line):
                # flush previous definition if any
                if collecting:
                    flush()

                collecting = True
                current_page = page_num
                buffer = []

                mm = DEF_META_RE.search(line)
                current_number = (mm.group(1).strip() if mm and mm.group(1) else None)
                current_term = (mm.group(2).strip() if mm and mm.group(2) else None)

                # Many books put body on the NEXT lines; do not include heading line
                continue

            # Collect body text
            if collecting:
                buffer.append(line)
                 # 🚨 Runaway protection: stop if definition grows too large
                if sum(len(x) for x in buffer) > 1200:
                    flush()

    # flush()
    return cards
