"""The plural forms of Macedonian, by their names in Unicode CLDR."""

from __future__ import annotations

from mktext import catalog
from mktext.findings import Finding, Message
from mktext.placeholders import placeholders

PLURAL_FORMS = frozenset({"one", "other"})
ORDINAL_FORMS = frozenset({"one", "two", "many", "other"})


def wrong_form() -> Finding:
    return catalog.UNKNOWN_FORM.finding(
        Message(
            "Macedonian has only the forms one and other", "Во македонскиот има само две форми: one и other"
        )
    )


def english_for_one(one: str, other: str) -> str:
    """The English to compare the form "one" with. It also covers 21, 31 and 101, so it needs the number."""
    return other if set(placeholders(one)) < set(placeholders(other)) else one
