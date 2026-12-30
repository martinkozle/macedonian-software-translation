"""The content of the files of one translation, the same for every format."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from mktext.findings import Finding, error


@dataclass(frozen=True)
class TextPair:
    """An English text and its translation, which is empty if there is none."""

    key: str
    english: str
    macedonian: str


@dataclass(frozen=True)
class LocatedFinding:
    """A finding and the key of the text that it is about."""

    key: str
    finding: Finding
    pair: TextPair | None = None
    """None for a finding about the file, such as a wrong header or an unknown key."""


@dataclass(frozen=True)
class Translation:
    pairs: list[TextPair]
    findings: list[LocatedFinding]
    untranslated: int


def count_empty(pairs: Iterable[TextPair]) -> int:
    return sum(not pair.macedonian for pair in pairs)


def unknown_key(key: str) -> LocatedFinding:
    message = error("this key is not in the English file", "Овој клуч го нема во англиската датотека")
    return LocatedFinding(key, message)
