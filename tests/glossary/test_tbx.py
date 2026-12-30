import xml.etree.ElementTree as ET
from collections.abc import Callable

from glossary.exports.tbx import tbx
from glossary.model import Entry


def _term_entries(text: str) -> list[str]:
    """Each term entry of the file, without the spaces between the elements."""
    entries: list[str] = []
    for element in ET.fromstring(text).iter("termEntry"):
        for part in element.iter():
            part.text = (part.text or "").strip()
            part.tail = ""
        entries.append(ET.tostring(element, encoding="unicode"))
    return entries


def test_start_of_the_file() -> None:
    lines = tbx([]).splitlines()
    assert lines[:2] == ['<?xml version="1.0" encoding="UTF-8"?>', '<martif type="TBX" xml:lang="en">']
    assert "        <title>English to Macedonian software glossary</title>" in lines


def test_preferred_and_forbidden_terms(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry(
        "rejected: [{term: сними, level: avoid, why: Old.}, {term: сејв, level: error, why: English & new}]"
    )
    english = (
        '<descrip type="definition">To keep a file.</descrip><langSet xml:lang="en"><tig><term>save</term>'
        '<termNote type="partOfSpeech">verb</termNote></tig></langSet>'
    )
    assert _term_entries(tbx([entry])) == [
        f'<termEntry id="save">{english}<langSet xml:lang="mk"><tig><term>зачувај</term>'
        '<note from="translator">The usual word. Not сними: Old. Not сејв: English &amp; new.'
        " Status: proposed.</note></tig></langSet></termEntry>",
        f'<termEntry id="save.not-1">{english}<langSet xml:lang="mk"><tig><term>сејв</term>'
        '<termNote type="administrativeStatus">forbidden</termNote>'
        '<note from="translator">English &amp; new. Use: зачувај.</note></tig></langSet></termEntry>',
    ]


def test_term_that_stays_english(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry(
        "{en: URL, mk: URL, keep_english: true, rejected: [{term: урл, level: error, why: x}]}"
    )
    preferred, forbidden = _term_entries(tbx([entry]))
    untranslatable = '<descrip type="Translation needed">No</descrip>'
    assert untranslatable in preferred
    assert untranslatable not in forbidden
