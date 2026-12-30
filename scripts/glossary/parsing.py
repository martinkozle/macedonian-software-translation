"""Turning the fields of the YAML files into the objects of the model."""

from glossary.fields import Fields
from glossary.model import (
    Confidence,
    Decision,
    Entry,
    Era,
    Evidence,
    Example,
    Form,
    KindOfEvidence,
    Precedent,
    Rejected,
    RejectionLevel,
    Source,
    SourceKind,
    Verb,
)


def parse_source(fields: Fields) -> Source:
    return Source(
        title=fields.text("title"),
        publisher=fields.text("publisher"),
        url=fields.text("url"),
        licence=fields.text("licence"),
        origin=fields.text("origin"),
        era=fields.text("era"),
        grade=fields.text("grade"),
        date=fields.text("date"),
        corpus=fields.texts("corpus"),
    )


def parse_entry(fields: Fields) -> Entry:
    """Read an entry that fits schema.json."""
    return Entry(
        id=fields.text("id"),
        english=fields.text("en"),
        part_of_speech=fields.text("pos"),
        definition=fields.text("definition"),
        macedonian=fields.text("mk"),
        keep_english=fields.flag("keep_english"),
        forms=_forms(fields.fields("forms")),
        context=fields.text("context"),
        status=fields.text("status"),
        confidence=Confidence(fields.text("confidence")),
        reason=fields.text("reason"),
        rejected=tuple(_rejected(item) for item in fields.list_of_fields("rejected")),
        precedents=tuple(_precedent(item) for item in fields.list_of_fields("precedents")),
        evidence=_evidence(fields.fields("evidence")),
        examples=tuple(_example(item) for item in fields.list_of_fields("examples")),
        see=fields.texts("see"),
        decided=_decision(fields.fields("decided")),
    )


def parse_verb(fields: Fields) -> Verb:
    """Read a verb that fits schema.json."""
    return Verb(
        imperative=fields.text("imperative"),
        imperative_plural=fields.text("imperative_plural"),
        perfective=fields.text("perfective"),
        imperfective=fields.text("imperfective"),
    )


def _forms(fields: Fields) -> tuple[Form, ...]:
    """The forms that are given; an empty text, false and null say nothing about the term."""
    return tuple(
        Form(name, value if isinstance(value, str) else None) for name, value in fields.items() if value
    )


def _rejected(fields: Fields) -> Rejected:
    return Rejected(
        term=fields.text("term"), level=RejectionLevel(fields.text("level")), why=fields.text("why")
    )


def _precedent(fields: Fields) -> Precedent:
    era = fields.text("era")
    return Precedent(
        source=fields.text("source"),
        id=fields.text("id"),
        english=fields.text("en"),
        macedonian=fields.text("mk"),
        supports=fields.flag("supports"),
        era=Era(era) if era else None,
        date=fields.text("date"),
        note=fields.text("note"),
    )


def _evidence(fields: Fields) -> Evidence | None:
    if not fields:
        return None
    by_kind = tuple(
        KindOfEvidence(SourceKind(item.text("kind")), item.text("finding"), item.texts("sources"))
        for item in fields.list_of_fields("by_kind")
    )
    return Evidence(fields.text("counted"), by_kind)


def _example(fields: Fields) -> Example:
    return Example(english=fields.text("en"), macedonian=fields.text("mk"), where=fields.text("where"))


def _decision(fields: Fields) -> Decision | None:
    return Decision(by=fields.text("by"), on=fields.text("on")) if fields else None
