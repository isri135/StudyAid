import typer
from .pdf_io import extract_pdf_pages
from .definitions import extract_definition_cards
from .export import export_anki_csv
from .toc import get_pdf_toc_entries, build_topic_ranges
from .study import choose_topic, filter_cards_by_topic, run_flashcard_session

app = typer.Typer(help="StudyAid: Extract definition flashcards and study them")


@app.command("export")
def export_cmd(
    pdf: str = typer.Argument(...),
    out: str = typer.Option("outputs/cards/definitions.csv"),
    preview: int = typer.Option(10),
):
    pages = extract_pdf_pages(pdf)
    cards = extract_definition_cards(pages)

    typer.echo(f"Found {len(cards)} definition cards.")
    for c in cards[:preview]:
        typer.echo(f"- {c.front} (p{c.source_page})")

    export_anki_csv(cards, out)
    typer.echo(f"Saved: {out}")


@app.command("study")
def study_cmd(
    pdf: str = typer.Argument(...),
    min_level: int = typer.Option(2, help="Minimum TOC level to treat as a topic (2 is a good default)"),
):
    toc = get_pdf_toc_entries(pdf)
    if not toc:
        typer.echo("No PDF TOC/bookmarks found. Cannot list topics.")
        raise typer.Exit(code=1)

    topics = build_topic_ranges(toc, min_level=min_level)
    if not topics:
        typer.echo("No topics found at that TOC level.")
        raise typer.Exit(code=1)

    pages = extract_pdf_pages(pdf)
    cards = extract_definition_cards(pages)

    topic = choose_topic(topics, cards)
    if not topic:
        typer.echo("Bye.")
        raise typer.Exit()

    topic_cards = filter_cards_by_topic(cards, topic)
    print(f"\nSelected: {topic['title']} (p{topic['start']}-{topic['end']})")
    run_flashcard_session(topic_cards)


if __name__ == "__main__":
    app()
