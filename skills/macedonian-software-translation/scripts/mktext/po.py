"""Parse gettext files (.po, .pot)."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

_FIELD = re.compile(r'(?P<name>msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s*(?P<value>".*")$')
_ESCAPE = re.compile(r"\\(.)")
_CONTROL_CHARACTERS = {"n": "\n", "t": "\t", "r": "\r"}


@dataclass(frozen=True)
class PoEntry:
    msgid: str
    msgid_plural: str | None = None
    msgstr: str = ""
    msgstr_one: str = ""
    msgstr_other: str = ""
    is_fuzzy: bool = False


def parse_po(text: str) -> Iterator[PoEntry]:
    lines = [line.strip() for line in text.splitlines()]
    return (_parse_entry(entry) for entry in _split_entries(lines))


def _split_entries(lines: Iterable[str]) -> Iterator[list[str]]:
    """The lines of each entry. A comment, msgctxt or msgid after a msgstr starts a new one."""
    entry: list[str] = []
    has_translation = False
    for line in lines:
        if has_translation and (line.startswith(("#", "msgctxt")) or _is_msgid(line)):
            yield entry
            entry = []
            has_translation = False
        entry.append(line)
        has_translation = has_translation or line.startswith("msgstr")
    if has_translation:
        yield entry


def _is_msgid(line: str) -> bool:
    return line.startswith("msgid") and not line.startswith("msgid_plural")


def _parse_entry(lines: Iterable[str]) -> PoEntry:
    fields: dict[str, str] = {}
    name = ""
    is_fuzzy = False
    for line in lines:
        field = _FIELD.match(line)
        if field:
            name = field["name"]
            fields[name] = _unquote(field["value"])
        elif line.startswith('"') and name:
            fields[name] += _unquote(line)
        elif line.startswith("#,") and "fuzzy" in line:
            is_fuzzy = True
    return PoEntry(
        msgid=fields.get("msgid", ""),
        msgid_plural=fields.get("msgid_plural"),
        msgstr=fields.get("msgstr", ""),
        msgstr_one=fields.get("msgstr[0]", ""),
        msgstr_other=fields.get("msgstr[1]", ""),
        is_fuzzy=is_fuzzy,
    )


def _unquote(quoted: str) -> str:
    return _ESCAPE.sub(lambda match: _CONTROL_CHARACTERS.get(match[1], match[1]), quoted[1:-1])
