"""Read XLIFF 1.2 and 2.x.

The codes inside a text become tags that have the id in the name, so that check_tags finds a missing one:
<x id="1"/> is <x-1/>, and <g id="2">text</g> is <g-2>text</g-2>.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from xml.etree.ElementTree import Element

from mktext.findings import BilingualError
from mktext.plurals import english_for_one
from mktext.translation import TextPair, Translation, count_empty
from mktext.xml_tree import local_name, parse_xml

_SPACE_ATTRIBUTE = "{http://www.w3.org/XML/1998/namespace}space"
_UNITS = ("trans-unit", "unit")  # 1.2 and 2.x
_WITHOUT_TRANSLATION = ("new", "needs-translation")
_STANDALONE_CODES = frozenset("x bx ex ph bpt ept it sc ec cp".split())
_ANNOTATIONS = frozenset({"mrk", "sm", "em"})
_OUTER_LINE_BREAKS = re.compile(r"^\s*\n\s*|\s*\n\s*$")
_LINE_BREAKS = re.compile(r"\s*\n\s*")
_ONE_AND_OTHER = {
    "[0]": "[1]",  # gettext
    "|plural.one": "|plural.other",  # Xcode, .xcstrings
    "/one:dict/:string": "/other:dict/:string",  # Xcode, .stringsdict
}
"""How the key of the form "one" ends, and the key of the form "other"."""


@dataclass(frozen=True)
class _Scope:
    """What an element inherits from the elements around it."""

    file: str = ""
    is_translatable: bool = True
    keeps_spaces: bool = False

    def inside(self, element: Element) -> _Scope:
        return replace(
            self,
            is_translatable=element.get("translate", "yes" if self.is_translatable else "no") != "no",
            keeps_spaces=element.get(_SPACE_ATTRIBUTE, "preserve" if self.keeps_spaces else "default")
            == "preserve",
        )


def translation_from_xliff(source: bytes) -> Translation:
    root = _parse_root(source)
    pairs = _compare_plurals(_all_pairs(root))
    return Translation(pairs, [], untranslated=count_empty(pairs), language=_declared_language(root))


def parse_xliff(source: bytes) -> list[TextPair]:
    """The texts to translate. The Macedonian is empty if a unit has no finished translation."""
    return _all_pairs(_parse_root(source))


def _parse_root(source: bytes) -> Element:
    root = parse_xml(source)
    if local_name(root) != "xliff":
        raise BilingualError("there is no <xliff> element", "Нема елемент <xliff>")
    return root


def _declared_language(root: Element) -> str:
    """The attribute of <xliff> in 2.x, or of the first <file> in 1.2."""
    in_files = [child.get("target-language", "") for child in root if local_name(child) == "file"]
    return root.get("trgLang") or (in_files[0] if in_files else "")


def _all_pairs(root: Element) -> list[TextPair]:
    files = [child for child in root if local_name(child) == "file"]
    return [
        pair
        for file in files
        for pair in _pairs(file, _Scope(_file_name(file) if len(files) > 1 else "").inside(file))
    ]


def _file_name(file: Element) -> str:
    return (file.get("original") or file.get("id") or "").rpartition("/")[2]


def _pairs(element: Element, scope: _Scope) -> Iterator[TextPair]:
    for child in element:
        child_scope = scope.inside(child)
        if local_name(child) not in _UNITS:
            yield from _pairs(child, child_scope)
        elif child_scope.is_translatable:
            pair = _read_unit(child, child_scope)
            if pair.english:
                yield pair


def _read_unit(unit: Element, scope: _Scope) -> TextPair:
    """The whole unit as one text: a translation may move a code or a sentence to another segment."""
    segments = [child for child in unit if local_name(child) in ("segment", "ignorable")] or [unit]
    sources = [_child(segment, "source") for segment in segments]
    name = unit.get("resname") or unit.get("name") or unit.get("id") or ""
    return TextPair(
        key=f"{scope.file}#{name}" if scope.file else name,
        english=_join(sources, scope),
        macedonian=_join(_targets(segments), scope),
    )


def _targets(segments: Sequence[Element]) -> list[Element]:
    """The translations in the order in which the app shows them; empty if one is not finished."""
    targets: dict[int, Element] = {}
    for position, segment in enumerate(segments, 1):
        target = _child(segment, "target")
        if target is None and local_name(segment) == "ignorable":
            target = _child(segment, "source")
        if target is None or target.get("state") in _WITHOUT_TRANSLATION:
            return []
        order = target.get("order", "")
        targets[int(order) if order.isdecimal() else position] = target
    return [targets[position] for position in sorted(targets)]


def _child(element: Element, name: str) -> Element | None:
    return next((child for child in element if local_name(child) == name), None)


def _join(texts: Sequence[Element | None], scope: _Scope) -> str:
    present = [text for text in texts if text is not None]
    joined = "".join(_text(text) for text in present)
    if any(scope.inside(text).keeps_spaces for text in present):
        return joined
    # Without xml:space="preserve", line breaks and indents are only the layout of the file.
    return _LINE_BREAKS.sub(" ", _OUTER_LINE_BREAKS.sub("", joined))


def _text(element: Element) -> str:
    children = "".join(_code(child) + (child.tail or "") for child in element)
    return (element.text or "") + children


def _code(element: Element) -> str:
    name = local_name(element)
    if name in _ANNOTATIONS:
        return _text(element)
    start = element.get("startRef", "")
    if name == "ec" and start:
        return f"</pc-{start}>"
    identifier = element.get("copyOf") or element.get("id") or element.get("hex", "")
    if name == "sc" and element.get("isolated") != "yes":  # the same as the start of a <pc>
        return f"<pc-{identifier}>"
    tag = f"{name}-{identifier}" if identifier else name
    content = "" if name in _STANDALONE_CODES else _text(element)
    return f"<{tag}>{content}</{tag}>" if content else f"<{tag}/>"


def _compare_plurals(pairs: Sequence[TextPair]) -> list[TextPair]:
    """The pairs, with the English for the form "one" that has the number."""
    english = {pair.key: pair.english for pair in pairs}
    return [replace(pair, english=_english_to_compare(pair, english)) for pair in pairs]


def _english_to_compare(pair: TextPair, english: dict[str, str]) -> str:
    for one, other in _ONE_AND_OTHER.items():
        if pair.key.endswith(one):
            return english_for_one(pair.english, english.get(pair.key[: -len(one)] + other, pair.english))
    return pair.english
