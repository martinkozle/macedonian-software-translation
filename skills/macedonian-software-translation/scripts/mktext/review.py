"""Check files or pairs of texts. The command line and the web page both start here."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from mktext import glossary
from mktext.files import read_translation
from mktext.language import require_macedonian
from mktext.rules import check
from mktext.translation import LocatedFinding, TextPair, count_empty


@dataclass(frozen=True)
class Review:
    checked: int
    """The number of texts that have a translation."""
    untranslated: int
    findings: list[LocatedFinding]


def review_files(paths: Sequence[Path]) -> Review:
    """Check the files of one translation. Raises ValueError or OSError if they cannot be read."""
    translation = read_translation(paths)
    require_macedonian(translation.pairs, translation.language)
    review = review_pairs(translation.pairs)
    return Review(review.checked, translation.untranslated, translation.findings + review.findings)


def review_pairs(pairs: Sequence[TextPair]) -> Review:
    terms = glossary.load()
    untranslated = count_empty(pairs)
    findings = [
        LocatedFinding(pair.key, finding, pair)
        for pair in pairs
        if pair.macedonian
        for finding in check(pair.english, pair.macedonian, terms)
    ]
    return Review(len(pairs) - untranslated, untranslated, findings)
