import pytest

from mktext.comparison import compare
from mktext.findings import Message

FILES = "{n, plural, one {# file.} other {# files…}}"


def test_plain_text_has_all_branches_without_syntax() -> None:
    texts = compare(FILES, "{n, plural, one {<b>#</b> датотека} other {# од {total}}}", [])
    assert texts.plain.split() == ["#", "датотека", "#", "од", "{}"]


def test_prose_has_no_code() -> None:
    texts = compare("x", "Отвори https://example.com или file.txt и `код` cе\u0300", [])
    assert texts.prose.split() == ["Отвори", "или", "и", "cѐ"]


@pytest.mark.parametrize(
    ("text", "end"),
    [
        pytest.param("Loading...", "…", id="three-dots"),
        pytest.param('The "file".', ".", id="full-stop"),
        pytest.param("Delete „{name}“?", "?", id="question-mark"),
        pytest.param("Open (now?)", "?", id="inside-brackets"),
        pytest.param("<b>Name:</b> ", ":", id="before-a-tag"),
        pytest.param(FILES, "…", id="last-branch-of-a-plural"),
        pytest.param("", "", id="empty"),
    ],
)
def test_end(text: str, end: str) -> None:
    texts = compare(text, text, [])
    assert (texts.english_end, texts.macedonian_end) == (end, end)


def test_broken_messages() -> None:
    good, broken = "{n, plural, other {#}}", "{n, plural, other {#}"
    problem = compare(good, broken, []).icu_problem
    assert problem == Message(
        "cannot read the branches of {n, plural}", "не може да се прочитаат гранките на {n, plural}"
    )
    assert compare(broken, good, []).icu_problem is None
    assert compare(broken, good, []).icu_pair is None
