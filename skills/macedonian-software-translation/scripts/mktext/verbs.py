"""Read references/verbs.tsv, the forms of the verbs that interfaces use."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from functools import cache
from pathlib import Path

TABLE = Path(__file__).resolve().parents[2] / "references" / "verbs.tsv"

_VOWELS = "аеиоу"


@dataclass(frozen=True)
class Verb:
    """One row of the table: a pair such as „додаде“ and „додава“, under the imperative that a button has."""

    imperative: str
    imperative_plural: str
    perfective: str
    """Third person singular, as after „да“. For a verb without a perfective pair, such as „следи“, its only
    form; the imperative belongs to it then."""
    imperfective: str
    """Third person singular."""

    @property
    def has_pair(self) -> bool:
        """Whether a prohibition needs another verb than the command does."""
        return self.perfective != self.imperfective

    @property
    def present_plural(self) -> str:
        """„додадете“, as after „да“ and „ќе“."""
        return f"{self.perfective}те"

    @property
    def lasting_imperative_plural(self) -> str:
        """The imperative of the imperfective verb: „додавајте“, „бришете“, „кријте“."""
        stem = self.imperfective[:-1]
        if self.imperfective.endswith("а"):
            return f"{self.imperfective}јте"
        return f"{stem}јте" if stem[-1] in _VOWELS else f"{stem}ете"


@cache
def load() -> tuple[Verb, ...]:
    with TABLE.open(encoding="utf-8", newline="") as file:
        return tuple(Verb(**row) for row in csv.DictReader(file, delimiter="\t"))
