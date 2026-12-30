"""Parse ICU messages such as "{count, plural, one {# file} other {# files}}"."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum
from typing import Union

from mktext.findings import BilingualError, Message

_COMPLEX_ARGUMENT = re.compile(
    r"\{\s*[\w.\-]+\s*,\s*(?:plural|select|selectordinal|number|date|time)\b",
)
_ARGUMENT_START = re.compile(r"\s*(?P<name>[\w.\-]*)\s*(?:,\s*(?P<type>\w+)\s*)?")
_BRANCH_SEPARATOR = re.compile(r"\s*(?:offset:\d+\s*)?")
_BRANCH_START = re.compile(r"(?P<name>=\d+|[\w\-]+)\s*\{")


class SelectionKind(Enum):
    PLURAL = "plural"
    SELECT = "select"
    ORDINAL = "selectordinal"


_BAD_ARGUMENT = Message("cannot read an argument", "не може да се прочита аргумент")
_SELECTION_KINDS = {kind.value: kind for kind in SelectionKind}


@dataclass(frozen=True)
class Text:
    value: str


@dataclass(frozen=True)
class Number:
    """The sign # in a branch of a plural."""


@dataclass(frozen=True)
class Argument:
    """A value that is inserted, such as {name} or {size, number}."""

    name: str


@dataclass(frozen=True)
class Selection:
    """An argument that chooses one of several messages."""

    name: str
    kind: SelectionKind
    branches: dict[str, IcuMessage]


Node = Union[Text, Number, Argument, Selection]
IcuMessage = tuple[Node, ...]


class _Parser:
    """Reads one text from left to right."""

    def __init__(self, source: str) -> None:
        self._source = source
        self._position = 0

    def parse(self) -> IcuMessage:
        message = self._message(in_plural=False)
        if self._position < len(self._source):
            raise BilingualError("a } without a {", "има } без {")
        return message

    def _message(self, *, in_plural: bool) -> IcuMessage:
        """The nodes up to the } that closes this message, or up to the end."""
        nodes: list[Node] = []
        text = ""
        while self._position < len(self._source) and not self._at("}"):
            if self._at("{") or (in_plural and self._at("#")):
                if text:
                    nodes.append(Text(text))
                    text = ""
                nodes.append(self._node(in_plural=in_plural))
            else:
                text += self._literal(in_plural=in_plural)
        if text:
            nodes.append(Text(text))
        return tuple(nodes)

    def _literal(self, *, in_plural: bool) -> str:
        """One character, or a quoted part: '' is an apostrophe, '{' a brace, '#' in a plural the sign #."""
        start = self._position
        if self._at("''"):
            self._position += 2
            return "'"
        if self._at("'{") or self._at("'}") or (in_plural and self._at("'#")):
            end = self._source.find("'", start + 1)
            if end < 0:
                end = len(self._source)
            self._position = end + 1
            return self._source[start + 1 : end]
        self._position += 1
        return self._source[start]

    def _node(self, *, in_plural: bool) -> Node:
        if self._at("#"):
            self._position += 1
            return Number()
        self._position += 1
        start = self._take(_ARGUMENT_START, _BAD_ARGUMENT)
        name = start["name"]
        kind = _SELECTION_KINDS.get(start["type"])
        if kind:
            return self._selection(name, kind, in_plural=in_plural)
        end = self._source.find("}", self._position)
        if end < 0:
            raise BilingualError("a { is not closed", "има { без }")
        self._position = end + 1
        return Argument(name)

    def _selection(self, name: str, kind: SelectionKind, *, in_plural: bool) -> Selection:
        problem = Message(
            f"cannot read the branches of {{{name}, {kind.value}}}",
            f"не може да се прочитаат гранките на {{{name}, {kind.value}}}",
        )
        branches: dict[str, IcuMessage] = {}
        if self._at(","):
            self._position += 1
        self._take(_BRANCH_SEPARATOR, problem)
        while not self._at("}"):
            branch = self._take(_BRANCH_START, problem)
            branches[branch["name"]] = self._message(in_plural=in_plural or kind is not SelectionKind.SELECT)
            if not self._at("}"):
                raise BilingualError("a { is not closed", "има { без }")
            self._position += 1
            self._take(_BRANCH_SEPARATOR, problem)
        self._position += 1
        return Selection(name, kind, branches)

    def _at(self, text: str) -> bool:
        return self._source.startswith(text, self._position)

    def _take(self, pattern: re.Pattern[str], problem: Message) -> re.Match[str]:
        match = pattern.match(self._source, self._position)
        if not match:
            raise BilingualError(problem.english, problem.macedonian)
        self._position = match.end()
        return match


def is_icu(text: str) -> bool:
    """Whether the text has more ICU syntax than plain {name} placeholders."""
    return bool(_COMPLEX_ARGUMENT.search(text))


def parse(text: str) -> IcuMessage:
    """The nodes of the message. Raises BilingualError if the syntax is broken."""
    return _Parser(text).parse()


def walk(message: IcuMessage) -> Iterator[Node]:
    """All nodes, also those in the branches."""
    for node in message:
        yield node
        if isinstance(node, Selection):
            for branch in node.branches.values():
                yield from walk(branch)


def all_text(message: IcuMessage) -> str:
    """The text of all branches one after another, with {} for each argument."""
    parts: list[str] = []
    for node in message:
        if isinstance(node, Text):
            parts.append(node.value)
        elif isinstance(node, Number):
            parts.append("#")
        elif isinstance(node, Argument):
            parts.append("{}")
        else:
            parts += [f" {all_text(branch)} " for branch in node.branches.values()]
    return "".join(parts)


def example(message: IcuMessage) -> str:
    """The sentence as shown for a large number, with 0 for each argument."""
    parts: list[str] = []
    for node in message:
        if isinstance(node, Text):
            parts.append(node.value)
        elif isinstance(node, Selection):
            parts.append(example(node.branches.get("other", ())))
        else:
            parts.append("0")
    return "".join(parts)
