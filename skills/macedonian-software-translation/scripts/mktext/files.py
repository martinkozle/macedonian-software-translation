"""Read translation files: JSON, ARB, gettext and tab-separated pairs."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from mktext.findings import Finding, Level, LocatedFinding
from mktext.placeholders import placeholders
from mktext.plurals import ORDINAL_FORMS, PLURAL_FORMS
from mktext.po import PoEntry, parse_po

# The keys of i18next (file_one) and Rails (file.one)
_PLURAL_KEY = re.compile(r"(?P<stem>.*[_.])(?P<form>zero|one|two|few|many|other)", re.DOTALL)
_PLURAL_RULE = re.compile(r"Plural-Forms:([^\n]*)")


@dataclass(frozen=True)
class TextPair:
    """An English text and its translation, which is empty if there is none."""

    key: str
    english: str
    macedonian: str


@dataclass(frozen=True)
class Translation:
    """The content of the files of one translation."""

    pairs: list[TextPair]
    findings: list[LocatedFinding]
    untranslated: int


def read_translation(paths: Sequence[Path]) -> Translation:
    """Read two JSON files, one .po file or one .tsv file. Raises ValueError for anything else."""
    suffixes = [path.suffix.lower() for path in paths]
    if len(paths) == 2 and set(suffixes) <= {".json", ".arb"}:
        english, macedonian = (dict(_json_texts(json.loads(_read_text(path)))) for path in paths)
        return compare_json(english, macedonian)
    if suffixes == [".po"]:
        return translation_from_po(_read_text(paths[0]))
    if suffixes == [".tsv"]:
        return translation_from_tsv(_read_text(paths[0]))
    raise ValueError("give two JSON files (English first), one .po file or one .tsv file")


def read_english(path: Path) -> list[str]:
    """The English texts of a file. A file of an unknown type is one text."""
    text = _read_text(path)
    suffix = path.suffix.lower()
    if suffix in (".json", ".arb"):
        return [value for _, value in _json_texts(json.loads(text))]
    if suffix in (".po", ".pot"):
        return [
            english
            for entry in parse_po(text)
            for english in (entry.msgid, entry.msgid_plural or "")
            if english
        ]
    return [text]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


# ---------------------------------------------------------------- JSON


def _json_texts(value: object, prefix: str = "") -> Iterator[tuple[str, str]]:
    """The key and the text of each string; the keys of nested objects are joined with dots."""
    for name, child in _json_children(value):
        if isinstance(child, str):
            yield prefix + name, child
        else:
            yield from _json_texts(child, f"{prefix}{name}.")


def _json_children(value: object) -> Iterator[tuple[str, object]]:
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
                findings.append(_error(key, "Macedonian has only the forms one and other"))
            elif form != "zero":
                english_text = _english_for_one(english.get(key, english_other), english_other)
                pairs.append(TextPair(key, english_text, text))
        elif key in english:
            pairs.append(TextPair(key, english[key], text))
        else:
            findings.append(_error(key, "this key is not in the English file"))
    return Translation(pairs, findings, untranslated=sum(not macedonian.get(key, "") for key in english))


def _error(key: str, message: str) -> LocatedFinding:
    return LocatedFinding(key, Finding(Level.ERROR, message))


def _english_for_one(one: str, other: str) -> str:
    """The English to compare the form "one" with. It also covers 21, 31 and 101, so it needs the number."""
    return other if set(placeholders(one)) < set(placeholders(other)) else one


# ---------------------------------------------------------------- gettext


def translation_from_po(text: str) -> Translation:
    pairs: list[TextPair] = []
    findings: list[LocatedFinding] = []
    fuzzy = 0
    for entry in parse_po(text):
        if not entry.msgid:
            findings += _check_po_header(entry.msgstr)
        elif entry.is_fuzzy:  # gettext does not show these
            fuzzy += 1
        else:
            pairs += _po_pairs(entry)
    return Translation(pairs, findings, untranslated=fuzzy + _count_empty(pairs))


def _check_po_header(header: str) -> Iterator[LocatedFinding]:
    rule = _PLURAL_RULE.search(header)
    if rule and not ("nplurals=2" in _without_spaces(rule[1]) and "%100" in _without_spaces(rule[1])):
        advice = "Plural-Forms should be: nplurals=2; plural=(n%10==1 && n%100!=11) ? 0 : 1;"
        yield LocatedFinding("header", Finding(Level.WARNING, advice))


def _without_spaces(text: str) -> str:
    return re.sub(r"\s", "", text)


def _po_pairs(entry: PoEntry) -> list[TextPair]:
    if entry.msgid_plural is None:
        return [TextPair(entry.msgid, entry.msgid, entry.msgstr)]
    english_for_one = _english_for_one(entry.msgid, entry.msgid_plural)
    return [
        TextPair(f"{entry.msgid} [0]", english_for_one, entry.msgstr_one),
        TextPair(f"{entry.msgid} [1]", entry.msgid_plural, entry.msgstr_other),
    ]


# ---------------------------------------------------------------- tab-separated pairs


def translation_from_tsv(text: str) -> Translation:
    pairs: list[TextPair] = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        cells = line.split("\t")
        if len(cells) < 2:
            raise ValueError(f"no tab in line {number}")
        pairs.append(TextPair(cells[0], cells[0], cells[1]))
    return Translation(pairs, [], untranslated=_count_empty(pairs))


def _count_empty(pairs: Sequence[TextPair]) -> int:
    return sum(not pair.macedonian for pair in pairs)
