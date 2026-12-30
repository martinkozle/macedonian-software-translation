import pytest

from mktext.findings import BilingualError
from mktext.xml_tree import local_name, parse_xml


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("<a>Додај</a>".encode(), id="utf-8"),
        pytest.param("<a>Додај</a>".encode("utf-8-sig"), id="utf-8-with-a-mark"),
        pytest.param('<?xml version="1.0" encoding="UTF-16"?><a>Додај</a>'.encode("utf-16"), id="utf-16"),
        pytest.param('<!DOCTYPE a PUBLIC "x" "x.dtd"><a>Додај</a>'.encode(), id="doctype-without-entities"),
    ],
)
def test_parse_xml(source: bytes) -> None:
    assert parse_xml(source).text == "Додај"


@pytest.mark.parametrize(
    "declaration",
    [
        pytest.param('<!ENTITY a "aaa"><!ENTITY b "&a;&a;&a;">', id="nested"),
        pytest.param('<!ENTITY a SYSTEM "file:///etc/passwd">', id="other-file"),
        pytest.param('<!ENTITY % a "x">', id="parameter"),
    ],
)
def test_entities_are_refused(declaration: str) -> None:
    with pytest.raises(BilingualError, match=r"defines an entity \(a\)"):
        parse_xml(f"<!DOCTYPE x [{declaration}]><x/>".encode())


@pytest.mark.parametrize(
    ("source", "english", "macedonian"),
    [
        pytest.param(
            b"<a>\n<b></a>",
            "the XML is broken: mismatched tag",
            "XML-датотеката е неисправна во ред 2",
            id="open-tag",
        ),
        pytest.param(
            b'<!DOCTYPE a SYSTEM "x.dtd"><a>&b;</a>',
            "the XML is broken: undefined entity",
            "XML-датотеката е неисправна во ред 1",
            id="undefined-entity",
        ),
        pytest.param(
            b'<?xml version="1.0" encoding="none"?><a/>',
            "the encoding of the XML is unknown",
            "Кодирањето на XML-датотеката е непознато",
            id="unknown-encoding",
        ),
    ],
)
def test_broken_xml(source: bytes, english: str, macedonian: str) -> None:
    with pytest.raises(BilingualError, match=english) as raised:
        parse_xml(source)
    assert raised.value.message.macedonian == macedonian


def test_local_name() -> None:
    root = parse_xml(b'<a xmlns="urn:x"><b xmlns=""/></a>')
    assert [local_name(root), local_name(root[0])] == ["a", "b"]
