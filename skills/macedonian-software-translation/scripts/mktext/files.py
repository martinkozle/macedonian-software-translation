"""Read translation files. The type of a file is known by the end of its name."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from mktext import catalog
from mktext.android import compare_android, parse_android
from mktext.findings import BilingualError, Message
from mktext.json_texts import compare_json, parse_json
from mktext.po import english_from_po, translation_from_po
from mktext.prose import compare_prose
from mktext.translation import TextPair, Translation, count_empty
from mktext.xliff import parse_xliff, translation_from_xliff

WHAT_TO_GIVE = Message(
    "give one .po, .xlf, .xliff or .tsv file, "
    "or two JSON, Android .xml, Markdown or .txt files, English first",
    "Потребна е една датотека .po, .xlf, .xliff или .tsv, "
    "или две датотеки JSON, .xml од Android, Markdown или .txt, прво англиската",
)
_JSON = frozenset({".json", ".arb"})
_XLIFF = frozenset({".xlf", ".xliff"})
_PROSE = frozenset({".md", ".markdown", ".txt"})


def read_translation(paths: Sequence[Path]) -> Translation:
    """Read one file with both languages, or two files. Raises ValueError for anything else."""
    translation = _read_by_type(paths)
    if not translation.pairs and any(
        located.finding.rule == catalog.UNKNOWN_KEY.title for located in translation.findings
    ):
        raise BilingualError(
            "the files are not from the same translation: they have no key in common",
            "Датотеките не се од ист превод: немаат ниту еден заеднички клуч",
        )
    if not (translation.pairs or translation.findings or translation.untranslated):
        raise BilingualError(
            "the file has no texts of a translation", "Во датотеката нема текстови од превод"
        )
    return translation


def _read_by_type(paths: Sequence[Path]) -> Translation:
    suffixes = [path.suffix.lower() for path in paths]
    if len(paths) == 2:
        english, macedonian = paths
        if set(suffixes) <= _JSON:
            return compare_json(parse_json(_read_text(english)), parse_json(_read_text(macedonian)))
        if set(suffixes) <= _PROSE:
            return compare_prose(_read_text(english), _read_text(macedonian))
        if suffixes == [".xml", ".xml"]:
            return compare_android(
                parse_android(english.read_bytes()), parse_android(macedonian.read_bytes())
            )
    elif suffixes == [".po"]:
        return translation_from_po(_read_text(paths[0]))
    elif suffixes == [".tsv"]:
        return translation_from_tsv(_read_text(paths[0]))
    elif len(paths) == 1 and suffixes[0] in _XLIFF:
        return translation_from_xliff(paths[0].read_bytes())
    raise BilingualError(WHAT_TO_GIVE.english, WHAT_TO_GIVE.macedonian)


def read_english(path: Path) -> list[str]:
    """The English texts of a file. A file of an unknown type is one text."""
    suffix = path.suffix.lower()
    if suffix == ".xml":
        return [text.text for text in parse_android(path.read_bytes()) if text.is_translatable]
    if suffix in _XLIFF:
        return [pair.english for pair in parse_xliff(path.read_bytes())]
    text = _read_text(path)
    if suffix in _JSON:
        return list(parse_json(text).values())
    if suffix in (".po", ".pot"):
        return english_from_po(text)
    return [text]


def _read_text(path: Path) -> str:
    try:
        # Not read_text, which makes a line end of a \r inside a text; the .po files of WordPress have some.
        return path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError as problem:
        raise BilingualError(
            "the file is not encoded in UTF-8", "Датотеката не е кодирана во UTF-8"
        ) from problem


def translation_from_tsv(text: str) -> Translation:
    """Read one pair per line: English, a tab, Macedonian."""
    pairs: list[TextPair] = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        cells = line.split("\t")
        if len(cells) < 2:
            raise BilingualError(f"no tab in line {number}", f"Во ред {number} нема табулатор")
        pairs.append(TextPair(cells[0], cells[0], cells[1]))
    return Translation(pairs, [], untranslated=count_empty(pairs))
