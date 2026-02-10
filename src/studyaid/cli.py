import typer
from .pdf_io import extract_pdf_pages
from .definitions import extract_definition_cards
from .export import export_anki_csv

app = typer.Typer(help="StudyAid: Create definition flashcards from digital PDFs")


@app.command()
def definitions(pdf: str, out: str = "outputs/cards/definitions.csv", preview: int = 10):
    """
    Extract definition flashcards from a digital PDF and export to Anki CSV.
    """
    pages = extract_pdf_pages(pdf)
    cards = extract_definition_cards(pages)

    typer.echo(f"Found {len(cards)} definition cards.")
    for c in cards[:preview]:
        typer.echo(f"- {c.front} (p{c.source_page})")

    export_anki_csv(cards, out)
    typer.echo(f"Saved: {out}")


if __name__ == "__main__":
    app()
