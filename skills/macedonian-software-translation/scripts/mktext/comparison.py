"""One pair of texts, prepared for the checks."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import cached_property

from mktext import icu
from mktext.findings import BilingualError, Message
from mktext.glossary import Term, find
from mktext.placeholders import TAG, replace_placeholders, visible

_CODE = re.compile(r"https?://\S+|&#?\w+;|\S+@\S+\.\S+|`[^`]*`|\S*[/\\_*=]\S*|\b[\w-]+\.[a-z]{2,4}\b")
_CLOSING_MARKS = " \n\"”“'’)"


@dataclass(frozen=True)
class IcuPair:
    english: icu.IcuMessage
    macedonian: icu.IcuMessage


@dataclass(frozen=True)
class Comparison:
    english: str
    macedonian: str
    terms: Sequence[Term]
    """The glossary terms that occur in the English text."""
    uses_icu: bool
    icu_pair: IcuPair | None = None
    """The parsed messages; None if one of them cannot be parsed."""
    icu_problem: Message | None = None
    """Why the Macedonian message cannot be parsed. Broken English is not a mistake of the translation."""

    @cached_property
    def plain(self) -> str:
        """The Macedonian text of all ICU branches, without tags and with {} for each placeholder."""
        text = icu.all_text(self.icu_pair.macedonian) if self.icu_pair else self.macedonian
        return replace_placeholders(text, "{}")

    @cached_property
    def prose(self) -> str:
        """The plain text without addresses, file names and code, and with each accent on its letter."""
        return _CODE.sub(" ", unicodedata.normalize("NFC", self.plain))

    @cached_property
    def english_end(self) -> str:
        return _last_character(icu.example(self.icu_pair.english) if self.icu_pair else self.english)

    @cached_property
    def macedonian_end(self) -> str:
        return _last_character(icu.example(self.icu_pair.macedonian) if self.icu_pair else self.macedonian)


def compare(english: str, macedonian: str, glossary: Iterable[Term]) -> Comparison:
    terms = find(glossary, visible(english))
    if not (icu.is_icu(english) or icu.is_icu(macedonian)):
        return Comparison(english, macedonian, terms, uses_icu=False)
    try:
        english_message = icu.parse(english)
    except BilingualError:
        return Comparison(english, macedonian, terms, uses_icu=True)
    try:
        macedonian_message = icu.parse(macedonian)
    except BilingualError as problem:
        return Comparison(english, macedonian, terms, uses_icu=True, icu_problem=problem.message)
    return Comparison(
        english, macedonian, terms, uses_icu=True, icu_pair=IcuPair(english_message, macedonian_message)
    )


def _last_character(text: str) -> str:
    """The last character before closing quotation marks and brackets."""
    text = TAG.sub("", text).rstrip(_CLOSING_MARKS)
    return "…" if text.endswith("...") else text[-1:]
