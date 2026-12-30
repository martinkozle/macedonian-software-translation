"""Read one string of an Android file: its tags, quotes and escapes."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from itertools import groupby
from xml.etree.ElementTree import Element

from mktext.xml_tree import local_name

_XLIFF_NAMESPACE = "{urn:oasis:names:tc:xliff:document:"
_QUOTE_OR_TEXT = re.compile(r'"|(?:[^"\\]|\\.?)+', re.DOTALL)
_WHITESPACE = " \t\r\n\f\v"  # not the no-break space
_SPACES = re.compile(f"[{_WHITESPACE}]+")
_ESCAPE = re.compile(r"(?P<code_points>(?:\\u[0-9a-fA-F]{4})+)|\\(?P<character>.)", re.DOTALL)
_CONTROL_CHARACTERS = {"n": "\n", "t": "\t"}


@dataclass(frozen=True)
class _Part:
    """A piece of a string: a tag as written, or a text with its escapes."""

    is_tag: bool
    value: str


def read_string(element: Element) -> str:
    """The text as the app gets it, with its tags.

    Android ends a quoted part at a tag but not at an <xliff:g>, so the texts around an <xliff:g> are one.
    """
    parts = _joined(_parts(element))
    text = "".join(part.value if part.is_tag else unescape(part.value) for part in parts)
    has_tags = len(parts) > 1
    # Android keeps a space before a first tag, also when it is only the layout of the file.
    return text.strip(_WHITESPACE) if has_tags else text


def _joined(parts: Iterable[_Part]) -> list[_Part]:
    """Texts that follow each other as one, without the spaces at the start and the end of the string."""
    joined = [
        _Part(is_tag, "".join(part.value for part in run))
        for is_tag, run in groupby(parts, key=lambda part: part.is_tag)
    ]
    joined[0] = replace(joined[0], value=joined[0].value.lstrip(_WHITESPACE))
    joined[-1] = replace(joined[-1], value=joined[-1].value.rstrip(_WHITESPACE))
    return joined


def _parts(element: Element) -> Iterator[_Part]:
    """The first and the last part are texts."""
    yield _Part(is_tag=False, value=element.text or "")
    for child in element:
        if child.tag.startswith(_XLIFF_NAMESPACE):
            yield from _parts(child)
        else:
            name = local_name(child)
            attributes = "".join(f' {key}="{value}"' for key, value in child.attrib.items())
            yield _Part(is_tag=True, value=f"<{name}{attributes}>")
            yield from _parts(child)
            yield _Part(is_tag=True, value=f"</{name}>")
        yield _Part(is_tag=False, value=child.tail or "")


def unescape(text: str) -> str:
    """The text without Android's escapes. Spaces outside double quotes become one space."""
    result = ""
    is_quoted = False
    for part in _QUOTE_OR_TEXT.findall(text):
        if part == '"':
            is_quoted = not is_quoted
        else:
            result += _ESCAPE.sub(_character, part if is_quoted else _SPACES.sub(" ", part))
    return result


def _character(escape: re.Match[str]) -> str:
    character = escape["character"]
    if character is not None:
        return _CONTROL_CHARACTERS.get(character, character)
    # Two escapes can be one character, such as an emoji.
    return bytes.fromhex(escape["code_points"].replace("\\u", "")).decode("utf-16-be", errors="replace")
