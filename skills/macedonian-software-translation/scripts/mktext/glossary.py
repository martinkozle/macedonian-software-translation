"""Read references/terms.tsv and find its terms in an English text."""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import cache, cached_property
from pathlib import Path
from typing import NamedTuple

TABLE = Path(__file__).resolve().parents[2] / "references" / "terms.tsv"
COLUMNS = ("en", "pos", "mk", "never", "sense", "note")

_ON_AS_A_STATE = re.compile(r"(?:^|: )on\s*$", re.IGNORECASE | re.MULTILINE)


class Span(NamedTuple):
    """The start and the end of a match in a text."""

    start: int
    end: int


@dataclass(frozen=True)
class Term:
    """One row of the glossary."""

    english: str
    part_of_speech: str
    macedonian: str
    never: str
    """Words not to use, separated by semicolons."""
    sense: str
    note: str

    @property
    def cells(self) -> tuple[str, ...]:
        """The row in the order of COLUMNS."""
        return (self.english, self.part_of_speech, self.macedonian, self.never, self.sense, self.note)

    @property
    def rejected_words(self) -> list[str]:
        return [word.strip() for word in self.never.split(";")]

    @cached_property
    def pattern(self) -> re.Pattern[str]:
        """Finds the English term, also in the plural and in the forms of a verb."""
        if self.english == "on":  # not the preposition
            return _ON_AS_A_STATE
        words = self.english.rstrip("?!. ").lower().split()
        phrase = r"[\s-]+".join(_any_of(_inflections(word)) for word in words)
        return re.compile(rf"(?<![\w-]){phrase}(?!\w)", re.IGNORECASE)

    def spans_in(self, text: str) -> list[Span]:
        return [Span(*match.span()) for match in self.pattern.finditer(text)]


def _any_of(words: Iterable[str]) -> str:
    longest_first = sorted(words, key=len, reverse=True)
    return "(?:" + "|".join(re.escape(word) for word in longest_first) + ")"


def _inflections(word: str) -> set[str]:
    forms = {word, word + "s", word + "es", word + "ed", word + "ing"}
    if word.endswith("e"):
        forms |= {word + "d", word[:-1] + "ing"}
    if re.search(r"[^aeiou]y$", word):
        forms |= {word[:-1] + "ies", word[:-1] + "ied"}
    if re.search(r"[aeiou][bdgmnprt]$", word):
        forms |= {word + word[-1] + "ed", word + word[-1] + "ing"}
    return forms


@cache
def load() -> tuple[Term, ...]:
    with TABLE.open(encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file, delimiter="\t")
        return tuple(
            Term(
                english=row["en"],
                part_of_speech=row["pos"],
                macedonian=row["mk"],
                never=row["never"] or "",
                sense=row["sense"] or "",
                note=row["note"] or "",
            )
            for row in rows
        )


def find(terms: Iterable[Term], text: str) -> list[Term]:
    """The terms that occur in the text. A term that occurs only inside a longer one is left out."""
    hits = [(term, spans) for term in terms if (spans := term.spans_in(text))]
    outermost = _outermost([span for _, spans in hits for span in spans])
    return [term for term, spans in hits if not outermost.isdisjoint(spans)]


def _outermost(spans: Sequence[Span]) -> set[Span]:
    """The spans that are not a part of a longer one."""
    outermost: set[Span] = set()
    covered_to = 0
    for span in sorted(spans, key=lambda span: (span.start, -span.end)):
        if span.end > covered_to:
            outermost.add(span)
            covered_to = span.end
    return outermost
