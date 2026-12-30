import pytest

from mktext import icu
from mktext.icu import Argument, Number, Selection, SelectionKind, Text

FILES = "{count, plural, one {# file} other {# files in {album}}} left"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("Add", (Text("Add"),), id="text"),
        pytest.param("Hi {name}!", (Text("Hi "), Argument("name"), Text("!")), id="argument"),
        pytest.param("{size, number, integer}", (Argument("size"),), id="argument-with-format"),
        pytest.param("It''s", (Text("It's"),), id="apostrophe"),
        pytest.param("a '{b}' c", (Text("a {b} c"),), id="quoted-braces"),
        pytest.param("don't", (Text("don't"),), id="apostrophe-in-a-word"),
        pytest.param("# {n}", (Text("# "), Argument("n")), id="number-sign-outside-a-plural"),
        pytest.param(
            "{n, plural, offset:1 =0 {no} other {#}}",
            (Selection("n", SelectionKind.PLURAL, {"=0": (Text("no"),), "other": (Number(),)}),),
            id="plural-with-offset",
        ),
        pytest.param(
            "{n, plural, other {'#'{n}}}",
            (Selection("n", SelectionKind.PLURAL, {"other": (Text("#"), Argument("n"))}),),
            id="quoted-number-sign",
        ),
        pytest.param(
            "{g, select, other {#}}",
            (Selection("g", SelectionKind.SELECT, {"other": (Text("#"),)}),),
            id="number-sign-in-a-select",
        ),
        pytest.param(
            "{n, selectordinal, other {{g, select, other {#}}}}",
            (
                Selection(
                    "n",
                    SelectionKind.ORDINAL,
                    {"other": (Selection("g", SelectionKind.SELECT, {"other": (Number(),)}),)},
                ),
            ),
            id="select-in-an-ordinal",
        ),
    ],
)
def test_parse(text: str, expected: icu.IcuMessage) -> None:
    assert icu.parse(text) == expected


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        pytest.param("a } b", "a } without a {", id="extra-brace"),
        pytest.param("{name", "a { is not closed", id="open-argument"),
        pytest.param("{n, plural, one {#", "a { is not closed", id="open-branch"),
        pytest.param("{n, plural, one {#}", r"cannot read the branches of \{n, plural\}", id="open-plural"),
        pytest.param(
            "{n, plural, one}", r"cannot read the branches of \{n, plural\}", id="branch-without-text"
        ),
    ],
)
def test_parse_reports_broken_syntax(text: str, problem: str) -> None:
    with pytest.raises(ValueError, match=problem):
        icu.parse(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(FILES, True, id="plural"),
        pytest.param("{size, number}", True, id="number"),
        pytest.param("Delete {name}?", False, id="plain-placeholder"),
        pytest.param("Add", False, id="text"),
    ],
)
def test_is_icu(text: str, expected: bool) -> None:
    assert icu.is_icu(text) is expected


def test_walk_enters_the_branches() -> None:
    names = [node.name for node in icu.walk(icu.parse(FILES)) if isinstance(node, (Argument, Selection))]
    assert names == ["count", "album"]


def test_all_text_has_every_branch() -> None:
    assert icu.all_text(icu.parse(FILES)) == " # file  # files in {}  left"


def test_example_is_for_a_large_number() -> None:
    assert icu.example(icu.parse(FILES)) == "0 files in 0 left"
