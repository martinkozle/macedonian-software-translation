"""Rules for one source in sources.yaml."""

import re
from collections.abc import Collection, Iterator

from glossary.findings import Problem, error
from glossary.model import Era, Source

ORIGINS = ("community", "professional", "unknown")
ERAS = tuple(era.value for era in Era)
GRADES = ("A", "B", "C", "D")  # see "Grades" in METHOD.md


def check_source(source: Source) -> Iterator[Problem]:
    yield from _missing_fields(source)
    yield from _unknown_value("origin", source.origin, ORIGINS)
    yield from _unknown_value("era", source.era, ERAS)
    yield from _unknown_value("grade", source.grade, GRADES)
    if source.url and not re.match(r"https?://\S+$", source.url):
        yield error("url is not a web address")


def _missing_fields(source: Source) -> Iterator[Problem]:
    required = {
        "title": source.title,
        "publisher": source.publisher,
        "url": source.url,
        "licence": source.licence,
        "origin": source.origin,
    }
    for field, value in required.items():
        if not value:
            yield error(f"'{field}' is missing")


def _unknown_value(field: str, value: str, allowed: Collection[str]) -> Iterator[Problem]:
    if value and value not in allowed:
        yield error(f"{field} '{value}' is not one of {', '.join(sorted(allowed))}")
