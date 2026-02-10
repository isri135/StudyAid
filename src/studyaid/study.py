import random
from typing import List
from .definitions import Flashcard


def choose_topic(topics, cards):
    # compute card counts per topic
    def count_for_topic(t):
        return sum(
            1
            for c in cards
            if c.source_page is not None and t["start"] <= c.source_page <= t["end"]
        )

    print("\n=== TOPICS (with definition counts) ===\n")
    for t in topics[:200]:
        indent = "  " * (t["level"] - 2)
        cnt = count_for_topic(t)
        end_display = t["end"] if t["end"] != 10**9 else "end"
        print(f"{t['idx']:>3}. {indent}{t['title']}  (p{t['start']}-{end_display})  [{cnt} cards]")

    print("\nPick a topic number with cards (or 0 to quit).")
    while True:
        s = input("> ").strip()
        if not s.isdigit():
            print("Please enter a number.")
            continue
        choice = int(s)
        if choice == 0:
            return None
        for t in topics:
            if t["idx"] == choice:
                return t
        print("Invalid topic number. Try again.")



def filter_cards_by_topic(cards: List[Flashcard], topic):
    return [c for c in cards if c.source_page and topic["start"] <= c.source_page <= topic["end"]]


def run_flashcard_session(cards: List[Flashcard]):
    if not cards:
        print("No definition cards found for this topic.")
        return

    random.shuffle(cards)
    print(f"\nStarting session with {len(cards)} cards.")
    print("Press Enter to reveal, type 'q' then Enter to quit.\n")

    for i, c in enumerate(cards, start=1):
        print(f"[{i}/{len(cards)}] Q: {c.front}  (p{c.source_page})")
        cmd = input("... ").strip().lower()
        if cmd == "q":
            break

        print(f"A: {c.back}\n")
        cmd2 = input("Enter = next | q = quit > ").strip().lower()
        if cmd2 == "q":
            break
        print("-" * 60)
