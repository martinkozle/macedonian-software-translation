"""Parse XML that may come from anybody."""

from __future__ import annotations

from typing import NoReturn
from xml.etree import ElementTree
from xml.parsers import expat

from mktext.findings import BilingualError


def parse_xml(source: bytes) -> ElementTree.Element:
    """The root element. Raises BilingualError if the XML is broken or defines entities."""
    try:
        _refuse_entities(source)
        return ElementTree.fromstring(source)
    except (expat.ExpatError, ElementTree.ParseError) as problem:
        line = problem.lineno if isinstance(problem, expat.ExpatError) else problem.position[0]
        raise BilingualError(
            f"the XML is broken: {problem}", f"XML-датотеката е неисправна во ред {line}"
        ) from problem
    except LookupError as problem:
        raise BilingualError(
            "the encoding of the XML is unknown", "Кодирањето на XML-датотеката е непознато"
        ) from problem


def _refuse_entities(source: bytes) -> None:
    """Entities can fill the memory (a "billion laughs"), and ElementTree has no option against them."""
    parser = expat.ParserCreate()
    parser.EntityDeclHandler = _refuse_entity
    parser.Parse(source, True)


def _refuse_entity(name: str, *_: object) -> NoReturn:
    raise BilingualError(
        f"the XML defines an entity ({name}); write its text in its place",
        f"XML-датотеката дефинира ентитет ({name}); на негово место треба да стои текстот",
    )


def local_name(element: ElementTree.Element) -> str:
    """The name without the namespace."""
    return element.tag.rpartition("}")[2]
