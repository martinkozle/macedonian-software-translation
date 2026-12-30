"""Rules that compare the entries of all files."""

import collections
from collections.abc import Iterator
from typing import NamedTuple

from glossary.checks.suggestion import did_you_mean
from glossary.findings import Finding, Problem, error, warning
from glossary.model import Entry, Glossary, RejectionLevel, Verb
from glossary.paths import VERBS_FILE
from glossary.text import normalized, variants
from glossary.verbs import verb_of


class _Translation(NamedTuple):
    english: str
    macedonian: str


class _PlacedEntry(NamedTuple):
    file: str
    id: str
    part_of_speech: str


class _PlacedVerb(NamedTuple):
    place: str
    verb: Verb


_PreferredBy = dict[_Translation, set[_PlacedEntry]]


def check_across_entries(glossary: Glossary) -> Iterator[Finding]:
    known_ids = [entry.id for entry in glossary.entries()]
    yield from _repeated_ids(glossary)
    yield from _repeated_verbs(glossary)
    preferred_by = _entries_by_preferred_term(glossary)
    for file, entries in glossary.topics.items():
        for entry in entries:
            for problem in _contradictions(file, entry, preferred_by):
                yield Finding(file, entry.id, problem)
            for problem in _references(entry, known_ids):
                yield Finding(file, entry.id, problem)


def _repeated_ids(glossary: Glossary) -> Iterator[Finding]:
    first_file: dict[str, str] = {}
    for file, entries in glossary.topics.items():
        for entry in entries:
            if entry.id in first_file:
                yield Finding(file, entry.id, error(f"duplicate id, first used in {first_file[entry.id]}"))
            else:
                first_file[entry.id] = file


def _repeated_verbs(glossary: Glossary) -> Iterator[Finding]:
    """verbs.tsv has one row for a verb, so all entries have to agree on its forms."""
    known: dict[str, _PlacedVerb] = {}
    for file, entries in glossary.topics.items():
        for entry in entries:
            verb = verb_of(entry)
            if verb is None:
                continue
            first = known.setdefault(verb.imperative, _PlacedVerb(entry.id, verb))
            if first.verb != verb:
                yield Finding(
                    file, entry.id, error(f"forms: '{verb.imperative}' has other forms in {first.place}")
                )
    for verb in glossary.other_verbs:
        place = known.setdefault(verb.imperative, _PlacedVerb(VERBS_FILE, verb)).place
        if known[verb.imperative].verb is not verb:
            yield Finding(VERBS_FILE, verb.imperative, error(f"not needed, {place} has the verb"))


def _entries_by_preferred_term(glossary: Glossary) -> _PreferredBy:
    preferred_by: _PreferredBy = collections.defaultdict(set)
    for file, entries in glossary.topics.items():
        for entry in entries:
            for term in variants(entry.macedonian):
                translation = _Translation(normalized(entry.english), term)
                preferred_by[translation].add(_PlacedEntry(file, entry.id, entry.part_of_speech))
    return preferred_by


def _contradictions(file: str, entry: Entry, preferred_by: _PreferredBy) -> Iterator[Problem]:
    """Terms that this entry rejects and another entry for the same English word prefers."""
    this_entry = _PlacedEntry(file, entry.id, entry.part_of_speech)
    for rejected in entry.rejected:
        others: set[_PlacedEntry] = set()
        for term in variants(rejected.term):
            others |= preferred_by.get(_Translation(normalized(entry.english), term), set())
        for other in sorted(others - {this_entry}):
            text = (
                f"'{rejected.term}' is marked '{rejected.level.value}' here"
                f" but preferred for '{entry.english}' in {other.file}:{other.id}"
            )
            if rejected.level is RejectionLevel.ERROR:
                yield error(text)
            elif other.part_of_speech == entry.part_of_speech:
                # With another part of speech, "use the verb, not the noun" is no contradiction.
                yield warning(text)


def _references(entry: Entry, known_ids: list[str]) -> Iterator[Problem]:
    for reference in entry.see:
        if reference not in known_ids:
            yield warning(f"see: no entry '{reference}'{did_you_mean(reference, known_ids)}")
        elif reference == entry.id:
            yield warning("see: points to itself")
