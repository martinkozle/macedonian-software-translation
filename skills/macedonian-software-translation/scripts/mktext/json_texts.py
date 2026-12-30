"""Pair the texts of two JSON or ARB files."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Mapping

from mktext.findings import BilingualError
from mktext.plurals import ORDINAL_FORMS, PLURAL_FORMS, english_for_one, wrong_form
from mktext.translation import LocatedFinding, TextPair, Translation, unknown_key

# The keys of i18next (file_one) and Rails (file.one)
_PLURAL_KEY = re.compile(r"(?P<stem>.*[_.])(?P<form>zero|one|two|few|many|other)", re.DOTALL)


def parse_json(source: str) -> dict[str, str]:
    """The texts by their keys; the keys of nested objects are joined with dots."""
    try:
        content: object = json.loads(source)
    except json.JSONDecodeError as problem:
        raise BilingualError(
            str(problem), f"JSON-датотеката е неисправна во ред {problem.lineno}, знак {problem.colno}"
        ) from problem
    return dict(_texts(content))


def _texts(value: object, prefix: str = "") -> Iterator[tuple[str, str]]:
    for name, child in _children(value):
        if isinstance(child, str):
            yield prefix + name, child
        else:
            yield from _texts(child, f"{prefix}{name}.")


def _children(value: object) -> Iterator[tuple[str, object]]:
    if isinstance(value, dict):
        for key, child in value.items():
            if not str(key).startswith("@"):  # ARB metadata
                yield str(key), child
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield str(index), child


def compare_json(english: Mapping[str, str], macedonian: Mapping[str, str]) -> Translation:
    """Pair the texts by their keys. Each plural form is compared with an English form."""
    pairs: list[TextPair] = []
    findings: list[LocatedFinding] = []
    for key, text in macedonian.items():
        if not text:
            continue
        plural_key = _PLURAL_KEY.fullmatch(key)
        english_other = english.get(plural_key["stem"] + "other") if plural_key else None
        if plural_key and english_other is not None:
            form = plural_key["form"]
            is_ordinal = plural_key["stem"].endswith("ordinal_")
            if form not in (ORDINAL_FORMS if is_ordinal else PLURAL_FORMS | {"zero"}):
                findings.append(LocatedFinding(key, wrong_form(), TextPair(key, english_other, text)))
            elif form != "zero":
                english_text = english_for_one(english.get(key, english_other), english_other)
                pairs.append(TextPair(key, english_text, text))
        elif key in english:
            pairs.append(TextPair(key, english[key], text))
        else:
            findings.append(unknown_key(key))
    return Translation(pairs, findings, untranslated=sum(not macedonian.get(key, "") for key in english))
