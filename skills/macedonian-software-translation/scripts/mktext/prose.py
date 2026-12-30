"""Pair the paragraphs of two Markdown or plain text files."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, replace
from enum import Enum
from itertools import zip_longest

from mktext.findings import BilingualError, Message
from mktext.translation import TextPair, Translation

_QUOTE = re.compile(r"(?:\s*>)+")
_HEADING = re.compile(r"#{1,6}\s")
_BULLET = re.compile(r"[-*+]\s")
_NUMBER = re.compile(r"(\d{1,9})[.)]\s")
# „- [x] “, „## “, „1. - “. Without them the grammar rules see where the text starts.
_MARKS = re.compile(r"(?:(?:[-*+]|\d{1,9}[.)]|#{1,6}|>)\s+(?:\[[ xX]\]\s+)?)+")
# A line such as „```x``` is code“ opens nothing: a backtick may not follow the opening ones.
_OPENING_FENCE = re.compile(r"`{3,}(?=[^`]*$)|~{3,}")


class Kind(Enum):
    HEADING = Message("a heading", "наслов")
    PARAGRAPH = Message("a paragraph", "пасус")
    LIST_ITEM = Message("a list item", "ставка")
    TABLE_ROW = Message("a table row", "ред на табела")


@dataclass(frozen=True)
class Block:
    """A piece of a file, joined to one line and without its mark, such as „- “."""

    line: int
    """Where it starts in the file, counted from 1."""
    kind: Kind
    text: str


def compare_prose(english: str, macedonian: str) -> Translation:
    """Pair the blocks by their order, as they have no keys. Raises BilingualError if their number differs."""
    originals, translations = split_blocks(english), split_blocks(macedonian)
    if len(originals) != len(translations):
        difference = _first_difference(originals, translations)
        raise BilingualError(
            f"the English file has {len(originals)} headings, paragraphs, list items and table rows, "
            f"the Macedonian one {len(translations)}. {difference.english}",
            f"Англиската датотека има {len(originals)} наслови, пасуси, ставки и редови на табели, "
            f"а македонската {len(translations)}. {difference.macedonian}",
        )
    pairs = [
        # site/src/text-row.ts knows this form of the key and shows it in the language of the page.
        TextPair(f"line {translation.line}", original.text, translation.text)
        for original, translation in zip(originals, translations)
    ]
    return Translation(pairs, [], untranslated=0)


def _first_difference(originals: Sequence[Block], translations: Sequence[Block]) -> Message:
    """Where the kinds differ for the first time; the missing block is there or a little before."""
    original, translation = next(
        (original, translation)
        for original, translation in zip_longest(originals, translations)
        if original is None or translation is None or original.kind is not translation.kind
    )
    in_english, in_macedonian = _place(original), _place(translation)
    return Message(
        f"The first difference: {in_english.english} in English, {in_macedonian.english} in Macedonian",
        f"Прва разлика: {in_english.macedonian} во англиската, {in_macedonian.macedonian} во македонската",
    )


def _place(block: Block | None) -> Message:
    if block is None:
        return Message("the end of the file", "крај")
    kind = block.kind.value
    return Message(f"{kind.english} (line {block.line})", f"{kind.macedonian} (ред {block.line})")


def split_blocks(text: str) -> list[Block]:
    """The blocks of a file without its front matter and its code.

    The two files can break the lines of a paragraph differently, so a paragraph is one block.
    """
    blocks: list[Block] = []
    fence = ""
    is_fence_quoted = was_quote = can_continue = False
    for number, line in enumerate(_blank_front_matter(text.splitlines()), 1):
        is_quote = bool(_QUOTE.match(line))
        starts_quote, was_quote = is_quote and not was_quote, is_quote
        written = _QUOTE.sub("", line, count=1).strip() if is_quote else line.strip()
        if fence:
            if _closes(fence, written if is_fence_quoted else line.strip()):
                fence = ""
            continue
        fence, is_fence_quoted = _opened_fence(written), is_quote
        if fence or not written:
            can_continue = False
            continue
        kind = _kind_of(written, blocks[-1].kind if can_continue else None)
        if can_continue and kind is Kind.PARAGRAPH and not starts_quote:
            blocks[-1] = replace(blocks[-1], text=f"{blocks[-1].text} {written}")
        else:
            is_marked = kind in (Kind.HEADING, Kind.LIST_ITEM)
            blocks.append(Block(number, kind, _MARKS.sub("", written, count=1) if is_marked else written))
            can_continue = kind is not Kind.HEADING
    return blocks


def _blank_front_matter(lines: Sequence[str]) -> list[str]:
    """The lines, with empty ones in place of a block between two „---“ at the start, such as Jekyll has."""
    if len(lines) > 1 and lines[0].rstrip() == "---" and lines[1].strip():
        for index, line in enumerate(lines[1:], 1):
            if line.rstrip() == "---":
                return [""] * (index + 1) + list(lines[index + 1 :])
    return list(lines)


def _opened_fence(written: str) -> str:
    """The backticks or tildes that open a block of code, or ""."""
    match = _OPENING_FENCE.match(written)
    return match.group() if match else ""


def _closes(fence: str, written: str) -> bool:
    """Whether the line has only the sign of the fence, at least as often: a longer one can hold a shorter."""
    return written.startswith(fence) and not written.strip(fence[0])


def _kind_of(written: str, open_kind: Kind | None) -> Kind:
    """The kind of a line, after the kind of the block that it could continue.

    In a paragraph only the number 1 starts a list, as in CommonMark: „1990. “ can be the end of a sentence.
    """
    if _HEADING.match(written):
        return Kind.HEADING
    number = _NUMBER.match(written)
    if _BULLET.match(written) or (number and (open_kind is not Kind.PARAGRAPH or number[1] == "1")):
        return Kind.LIST_ITEM
    return Kind.TABLE_ROW if written.startswith("|") else Kind.PARAGRAPH
