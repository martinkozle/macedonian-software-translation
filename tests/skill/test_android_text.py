import pytest

from mktext.android_text import read_string, unescape
from mktext.xml_tree import parse_xml


@pytest.mark.parametrize(
    ("escaped", "text"),
    [
        pytest.param(r"It\'s \"new\"", 'It\'s "new"', id="quotation-marks"),
        pytest.param(r"\@home \?", "@home ?", id="first-characters"),
        pytest.param(r"One\nTwo\tThree", "One\nTwo\tThree", id="control-characters"),
        pytest.param(r"Loading\u2026", "Loading…", id="code-point"),
        pytest.param(r"\ud83d\ude00", "😀", id="two-code-points-for-one-character"),
        pytest.param(r"C:\\u0041", r"C:\u0041", id="escaped-backslash"),
        pytest.param("One\n    two", "One two", id="layout"),
        pytest.param('"One\n  two  "', "One\n  two  ", id="quoted-spaces"),
        pytest.param('a  b "c  d" e  f', "a b c  d e f", id="quoted-part"),
        pytest.param("10\u00a0%", "10\u00a0%", id="no-break-space"),
    ],
)
def test_unescape(escaped: str, text: str) -> None:
    assert unescape(escaped) == text


@pytest.mark.parametrize(
    ("source", "text"),
    [
        pytest.param("\n  Add\n", "Add", id="layout-around-the-text"),
        pytest.param('"Name: "', "Name: ", id="quoted-space-at-the-end"),
        pytest.param("<b>Go</b> there", "<b>Go</b> there", id="tag"),
        pytest.param("\n  <b>Go</b>\n", "<b>Go</b>", id="layout-around-a-tag"),
        pytest.param('<a href="x">Go</a><br/>', '<a href="x">Go</a><br></br>', id="attribute-and-empty-tag"),
        pytest.param("Go to &lt;b>%s&lt;/b>", "Go to <b>%s</b>", id="escaped-tag"),
        pytest.param("<![CDATA[<b>Go</b> & stay]]>", "<b>Go</b> & stay", id="cdata"),
        pytest.param('Hi <x:g id="n" example="Ana">%1$s</x:g>!', "Hi %1$s!", id="xliff-g"),
        pytest.param("\"It's  <x:g>%s</x:g>  'x'\"", "It's  %s  'x'", id="quotes-around-xliff-g"),
        pytest.param("Go<!-- note --> on", "Go on", id="comment"),
    ],
)
def test_read_string(source: str, text: str) -> None:
    element = parse_xml(f'<string xmlns:x="urn:oasis:names:tc:xliff:document:1.2">{source}</string>'.encode())
    assert read_string(element) == text
