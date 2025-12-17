from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Tuple

INPUT_FILE = Path("depression_dataset_reddit_cleaned.csv")
OUTPUT_FILE = Path("stress.csv")

NUCLEAR_PHRASES: Tuple[str, ...] = (
    "kill myself",
    "killing myself",
    "end my life",
    "end it all",
    "end it",
    "want to die",
    "want to end my life",
    "want die",
    "suicide",
    "suicidal",
    "no reason to live",
    "nothing to live for",
    "life isn't worth",
    "overdose",
    "od on",
    "hang myself",
    "jump off",
    "cut my wrists",
)

HIGH_PHRASES: Tuple[str, ...] = (
    "self harm",
    "self-harm",
    "selfharm",
    "cut myself",
    "cutting",
    "hurt myself",
    "can't go on",
    "cant go on",
    "can't take it",
    "cant take it",
    "hopeless",
    "worthless",
    "empty inside",
    "severe anxiety",
    "panic attack",
    "panic attacks",
    "crying all the time",
    "breaking down",
)

MEDIUM_PHRASES: Tuple[str, ...] = (
    "depressed",
    "depression",
    "sad",
    "anxious",
    "anxiety",
    "lonely",
    "alone",
    "stressed",
    "stress",
    "tired",
    "exhausted",
    "can't sleep",
    "insomnia",
    "overwhelmed",
    "struggling",
    "crying",
    "down",
    "low",
)

SOOTHING_PHRASES: Tuple[str, ...] = (
    "feeling better",
    "getting better",
    "feeling ok",
    "feel ok",
    "doing better",
    "supportive",
    "talked to someone",
    "therapy",
    "therapist",
)


def score_text(text: str) -> int:
    """Return a stress level from 0 (calm) to 3 (nuclear) for the given text."""

    lowered = text.lower()

    if any(phrase in lowered for phrase in NUCLEAR_PHRASES):
        return 3

    score = 0

    def accumulate(phrases: Iterable[str], weight: int) -> None:
        nonlocal score
        for phrase in phrases:
            count = lowered.count(phrase)
            if count:
                score += weight * count

    accumulate(HIGH_PHRASES, 2)
    accumulate(MEDIUM_PHRASES, 1)
    accumulate(SOOTHING_PHRASES, -1)

    if score >= 5:
        return 3
    if score >= 3:
        return 2
    if score >= 1:
        return 1
    return 0


def relabel_dataset(input_path: Path, output_path: Path) -> None:
    with input_path.open(newline='', encoding='utf-8') as infile, output_path.open(
        'w', newline='', encoding='utf-8'
    ) as outfile:
        reader = csv.DictReader(infile)
        if reader.fieldnames is None:
            raise ValueError("Input CSV must include headers.")

        fieldnames = reader.fieldnames
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            clean_text = row.get('clean_text', '') or ''
            row['is_depression'] = score_text(clean_text)
            writer.writerow(row)


def main() -> None:
    relabel_dataset(INPUT_FILE, OUTPUT_FILE)


if __name__ == "__main__":
    main()
