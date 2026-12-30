"""The formats with one line per entry: CSV for two translation tools and TSV for the skill."""

import collections
import csv
import io
from collections.abc import Iterable, Sequence
from dataclasses import astuple, fields

from glossary.exports.note import translator_note
from glossary.model import Entry, RejectionLevel, Verb
from glossary.text import mixed_scripts, normalized, one_line

GLOTPRESS_PARTS_OF_SPEECH = {"phrase": "expression", "abbreviation": "noun", "proper noun": "noun"}


def weblate_csv(entries: Iterable[Entry]) -> str:
    header = ["source", "target", "context", "translator_comments", "developer_comments"]
    rows = [
        [entry.english, entry.macedonian, entry.id, translator_note(entry), one_line(entry.definition)]
        for entry in entries
    ]
    return _table(header, rows, delimiter=",")


def glotpress_csv(entries: Iterable[Entry]) -> str:
    rows = [
        [
            entry.english,
            entry.macedonian,
            GLOTPRESS_PARTS_OF_SPEECH.get(entry.part_of_speech, entry.part_of_speech),
            f"{one_line(entry.definition)} {translator_note(entry)}",
        ]
        for entry in entries
    ]
    return _table(["en", "mk", "pos", "description"], rows, delimiter=",")


def skill_tsv(entries: Sequence[Entry]) -> str:
    """A compact table: a language model reads it, so every column has to be worth its tokens."""
    entries_of_word = collections.Counter(normalized(entry.english) for entry in entries)
    rows = [
        [
            entry.english,
            entry.part_of_speech,
            entry.macedonian,
            "; ".join(_terms_to_avoid(entry)),
            # The sense is only needed when the English word has more than one row.
            one_line(entry.definition) if entries_of_word[normalized(entry.english)] > 1 else "",
            one_line(entry.context),
        ]
        for entry in entries
    ]
    return _table(["en", "pos", "mk", "never", "sense", "note"], rows, delimiter="\t")


def verbs_tsv(verbs: Iterable[Verb]) -> str:
    header = [field.name for field in fields(Verb)]
    return _table(header, [list(astuple(verb)) for verb in verbs], delimiter="\t")


def _terms_to_avoid(entry: Entry) -> list[str]:
    rejected = (
        *entry.terms_rejected_as(RejectionLevel.ERROR),
        *entry.terms_rejected_as(RejectionLevel.AVOID),
    )
    # A Cyrillic word with a Latin letter looks the same as the right one; check.py of the skill finds it.
    return [item.term for item in rejected if not any(mixed_scripts(item.term))]


def _table(header: list[str], rows: list[list[str]], delimiter: str) -> str:
    output = io.StringIO()
    writer = csv.writer(output, delimiter=delimiter, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return output.getvalue()
