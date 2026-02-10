from pathlib import Path
import csv
from typing import List
from .definitions import Flashcard


def export_anki_csv(cards: List[Flashcard], out_path: str):
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        # Front, Back, Tags (Anki import-friendly)
        writer.writerow(["Front", "Back", "Tags"])
        for c in cards:
            tags = []
            if c.source_page is not None:
                tags.append(f"p{c.source_page}")
            writer.writerow([c.front, c.back, " ".join(tags)])
