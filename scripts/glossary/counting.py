"""Counting how many projects translate an English text in a certain way."""

import collections
import csv
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import NamedTuple

from glossary.corpus import CorpusRow, read_jsonl, read_rows
from glossary.fields import Fields
from glossary.model import Era

# The start of a source's name says to which project it belongs. All other sources are a project of their own.
SOURCE_PREFIXES_OF_PROJECT = {
    "android": ("aosp", "androidx", "material-components-android"),
    "chrome": ("chromium",),
    "mozilla": ("firefox", "thunderbird", "mozilla"),
    "wikimedia": ("mediawiki", "wikipedia", "commons-android"),
    "wordpress": ("wordpress",),
    "nextcloud": ("nextcloud", "owncloud"),
    "kde": ("kde",),
    "gnome": ("gnome", "mate"),
    "openstreetmap": ("openstreetmap", "osm-id"),
    "signal": ("signal",),
    "microsoft": ("microsoft",),
    "government": ("mio-poimnik",),
}
ALL_PUBLISHERS = "all"
PROJECTS_OF_PUBLISHER = {
    "google": {"android", "chrome"},
    "microsoft": {"microsoft"},
    "mozilla": {"mozilla"},
    "government": {"government"},
    "professional": {"android", "chrome", "microsoft", "mozilla", "government"},
}


class Scope(Enum):
    """What a pattern has to match: a whole label, or any part of a text."""

    LABEL = "label"
    TEXT = "text"


class Translation(NamedTuple):
    project: str
    english: str
    macedonian: str


@dataclass(frozen=True)
class Query:
    """Two regular expressions; an empty Macedonian one accepts every translation."""

    english: str
    macedonian: str
    scope: Scope
    publisher: str


@dataclass(frozen=True)
class RecordedCount:
    """One row of counts.tsv: a number quoted in terms/ and the query that gave it."""

    entry: str
    query: Query
    projects: int
    strings: int


class _DatedText(NamedTuple):
    """What a line of dates.jsonl dates: one text, or all texts with this key if there is no text."""

    source: str
    key: str
    english: str = ""
    macedonian: str = ""


def load_old_translations(folder: Path) -> list[Translation]:
    """The texts in the corpus that are shown to be from before December 2022."""
    eras = _read_eras(folder / "dates.jsonl")
    return [
        Translation(_project(path.stem), _clean(row.english), _clean(row.macedonian))
        for path in sorted(folder.glob("*.jsonl"))
        if _is_counted(path.stem)
        for row in read_rows(path)
        if _is_usable(path.stem, row) and _era(path.stem, row, eras) == Era.BEFORE.value
    ]


def count(translations: Iterable[Translation], query: Query) -> collections.Counter[str]:
    """The number of matching texts in each project that has one."""
    if query.scope is Scope.LABEL:
        matching = _matching_labels(translations, query)
    else:
        matching = _matching_texts(translations, query)
    projects = (translation.project for translation in matching)
    if query.publisher == ALL_PUBLISHERS:
        return collections.Counter(projects)
    wanted = PROJECTS_OF_PUBLISHER[query.publisher]
    return collections.Counter(project for project in projects if project in wanted)


def read_recorded_counts(path: Path) -> list[RecordedCount]:
    with path.open(encoding="utf-8", newline="") as file:
        return [
            RecordedCount(
                entry=row["entry"],
                query=Query(row["english"], row["macedonian"], Scope(row["scope"]), row["from"]),
                projects=int(row["projects"]),
                strings=int(row["strings"]),
            )
            for row in csv.DictReader(file, delimiter="\t")
        ]


def _matching_labels(translations: Iterable[Translation], query: Query) -> Iterator[Translation]:
    english = re.compile(query.english, re.IGNORECASE)
    macedonian = re.compile(query.macedonian, re.IGNORECASE)
    for translation in translations:
        if english.fullmatch(translation.english) and (
            not query.macedonian or macedonian.fullmatch(translation.macedonian)
        ):
            yield translation


def _matching_texts(translations: Iterable[Translation], query: Query) -> Iterator[Translation]:
    english = re.compile(query.english, re.IGNORECASE)
    macedonian = re.compile(rf"(?<!\w)(?:{query.macedonian})", re.IGNORECASE)  # only at the start of a word
    for translation in translations:
        if english.search(translation.english) and macedonian.search(translation.macedonian):
            yield translation


def _read_eras(path: Path) -> dict[_DatedText, str]:
    return {_dated_text(fields): fields.text("era") for fields in read_jsonl(path)}


def _dated_text(fields: Fields) -> _DatedText:
    return _DatedText(fields.text("source"), fields.text("key"), fields.text("en"), fields.text("mk"))


def _era(source: str, row: CorpusRow, eras: dict[_DatedText, str]) -> str | None:
    """The era of the most exact date: for this text, for its key, or for the whole source."""
    candidates = (
        _DatedText(source, row.key, row.english, row.macedonian),
        _DatedText(source, row.key),
        _DatedText(source, "*"),
    )
    return next((eras[candidate] for candidate in candidates if candidate in eras), None)


def _is_counted(source: str) -> bool:
    """Academic works are counted by hand."""
    return source not in ("dates", "academic") and not source.startswith("finki")


def _is_usable(source: str, row: CorpusRow) -> bool:
    has_both_texts = bool(row.english and row.macedonian)
    return has_both_texts and (row.origin != "unknown" or source.startswith("signal"))


def _project(source: str) -> str:
    for project, prefixes in SOURCE_PREFIXES_OF_PROJECT.items():
        if source.startswith(prefixes):
            return project
    return source


def _clean(text: str) -> str:
    """Remove the signs that differ between projects: keyboard shortcuts and the punctuation at the end."""
    return text.replace("_", "").replace("&", "").strip().rstrip(".…:").strip()
