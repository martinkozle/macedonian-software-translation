"""The glossary as typed objects. schema.json describes the fields of an entry and lists the allowed values.

A value is an enum only where the scripts depend on it; the others stay text. An empty text means that the
optional field is not there.
"""

from collections.abc import Iterator
from dataclasses import dataclass, replace
from enum import Enum


class Confidence(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RejectionLevel(Enum):
    ERROR = "error"
    AVOID = "avoid"


class Era(Enum):
    """When a Macedonian text was written, seen from December 2022."""

    BEFORE = "before"
    AFTER = "after"
    MIXED = "mixed"  # only for a source; a precedent has one era
    UNKNOWN = "unknown"


class SourceKind(Enum):
    """The kinds of source in "evidence", in the order in which an entry lists them."""

    NORM = "norm"
    LINGUIST = "linguist"
    OFFICIAL = "official"
    SCHOOL = "school"
    BOOKS = "books"
    ACADEMIC = "academic"
    SOFTWARE = "software"
    LOCAL = "local"
    MEDIA = "media"
    WEB = "web"
    FORUMS = "forums"
    TRANSLATION = "translation"


@dataclass(frozen=True)
class Form:
    name: str
    text: str | None  # None for a property without a text, such as "invariable: true"


@dataclass(frozen=True)
class Rejected:
    """A Macedonian term that translators should not use for this entry."""

    term: str
    level: RejectionLevel
    why: str


@dataclass(frozen=True)
class Precedent:
    """A published translation, which may agree with the entry or not."""

    source: str
    id: str
    english: str
    macedonian: str
    supports: bool
    era: Era | None
    date: str
    note: str


@dataclass(frozen=True)
class KindOfEvidence:
    """What one kind of source says about the term."""

    kind: SourceKind
    finding: str
    sources: tuple[str, ...]


@dataclass(frozen=True)
class Evidence:
    counted: str
    by_kind: tuple[KindOfEvidence, ...]


@dataclass(frozen=True)
class Example:
    english: str
    macedonian: str
    where: str


@dataclass(frozen=True)
class Decision:
    by: str
    on: str


@dataclass(frozen=True)
class Entry:
    """One meaning of an English term and its preferred translation."""

    id: str
    english: str
    part_of_speech: str
    definition: str
    macedonian: str
    keep_english: bool
    forms: tuple[Form, ...]
    context: str
    status: str
    confidence: Confidence
    reason: str
    rejected: tuple[Rejected, ...]
    precedents: tuple[Precedent, ...]
    evidence: Evidence | None
    examples: tuple[Example, ...]
    see: tuple[str, ...]
    decided: Decision | None

    def terms_rejected_as(self, level: RejectionLevel) -> tuple[Rejected, ...]:
        return tuple(rejected for rejected in self.rejected if rejected.level is level)


@dataclass(frozen=True)
class Source:
    """One source in sources.yaml. No schema covers that file, so every value is text as it was written."""

    title: str
    publisher: str
    url: str
    licence: str
    origin: str
    era: str
    grade: str
    date: str
    corpus: tuple[str, ...]


@dataclass(frozen=True)
class Verb:
    """The forms of one verb, a single word each."""

    imperative: str
    imperative_plural: str
    perfective: str
    """Third person singular, as after „да“. The imperfective form if the imperative is of that verb."""
    imperfective: str


@dataclass(frozen=True)
class Glossary:
    sources: dict[str, Source]
    topics: dict[str, tuple[Entry, ...]]  # by the name of the file in terms/
    other_verbs: tuple[Verb, ...] = ()  # from verbs.yaml

    def entries(self) -> Iterator[Entry]:
        for entries in self.topics.values():
            yield from entries

    def without_repeated_ids(self) -> "Glossary":
        """Keep only the first of several entries with the same id."""
        seen: set[str] = set()
        topics: dict[str, tuple[Entry, ...]] = {}
        for file, entries in self.topics.items():
            kept: list[Entry] = []
            for entry in entries:
                if entry.id not in seen:
                    seen.add(entry.id)
                    kept.append(entry)
            topics[file] = tuple(kept)
        return replace(self, topics=topics)
