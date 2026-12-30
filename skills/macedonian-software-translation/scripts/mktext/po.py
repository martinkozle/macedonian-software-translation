"""Read gettext files (.po, .pot)."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from mktext import catalog
from mktext.findings import BilingualError, Message
from mktext.plurals import english_for_one
from mktext.translation import LocatedFinding, TextPair, Translation, count_empty

_QUOTED = r'"(?:[^"\\]|\\.)*"'
_FIELD = re.compile(rf"(?P<name>msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s*(?P<value>{_QUOTED})$")
_CORRECT_LINE = re.compile(rf"$|#|{_QUOTED}$|{_FIELD.pattern}")
_ESCAPE = re.compile(r"\\(.)")
_CONTROL_CHARACTERS = {"n": "\n", "t": "\t", "r": "\r"}
_LANGUAGE = re.compile(r"^Language:[ \t]*(\S+)", re.MULTILINE)
_PLURAL_RULE = re.compile(r"Plural-Forms:([^\n]*)")
_RIGHT_PLURAL_RULE = "nplurals=2; plural=(n%10==1 && n%100!=11) ? 0 : 1;"


@dataclass(frozen=True)
class PoEntry:
    msgid: str
    msgid_plural: str | None = None
    msgstr: str = ""
    msgstr_one: str = ""
    msgstr_other: str = ""
    is_fuzzy: bool = False


def parse_po(text: str) -> list[PoEntry]:
    lines = [line.strip() for line in text.split("\n")]  # not splitlines, which also splits at \r
    for number, line in enumerate(lines, 1):
        if not _CORRECT_LINE.match(line):
            raise BilingualError(
                f"line {number} is not correct: {line[:80]}", f"Ред {number} не е исправен: {line[:80]}"
            )
    return [_parse_entry(entry) for entry in _split_entries(lines)]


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


def translation_from_po(text: str) -> Translation:
    pairs: list[TextPair] = []
    findings: list[LocatedFinding] = []
    fuzzy = 0
    language = ""
    for entry in parse_po(text):
        if not entry.msgid:
            findings += _check_header(entry.msgstr)
            language = _declared_language(entry.msgstr)
        elif entry.is_fuzzy:  # gettext does not show these
            fuzzy += 1
        else:
            pairs += _pairs(entry)
    return Translation(pairs, findings, untranslated=fuzzy + count_empty(pairs), language=language)


def _declared_language(header: str) -> str:
    return next((match.group(1) for match in _LANGUAGE.finditer(header)), "")


def english_from_po(text: str) -> list[str]:
    return [
        english for entry in parse_po(text) for english in (entry.msgid, entry.msgid_plural or "") if english
    ]


def _check_header(header: str) -> Iterator[LocatedFinding]:
    rule = _PLURAL_RULE.search(header)
    if rule and not ("nplurals=2" in _without_spaces(rule[1]) and "%100" in _without_spaces(rule[1])):
        message = Message(
            f"Plural-Forms should be: {_RIGHT_PLURAL_RULE}",
            f"Plural-Forms треба да биде: {_RIGHT_PLURAL_RULE}",
        )
        yield LocatedFinding("header", catalog.PLURAL_HEADER.finding(message))


def _without_spaces(text: str) -> str:
    return re.sub(r"\s", "", text)


def _pairs(entry: PoEntry) -> list[TextPair]:
    if entry.msgid_plural is None:
        return [TextPair(entry.msgid, entry.msgid, entry.msgstr)]
    return [
        TextPair(f"{entry.msgid} [0]", english_for_one(entry.msgid, entry.msgid_plural), entry.msgstr_one),
        TextPair(f"{entry.msgid} [1]", entry.msgid_plural, entry.msgstr_other),
    ]
