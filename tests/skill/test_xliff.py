from __future__ import annotations

import pytest

from mktext.findings import BilingualError
from mktext.rules import check
from mktext.translation import TextPair
from mktext.xliff import parse_xliff, translation_from_xliff


def xliff_1(body: str) -> bytes:
    return (
        '<xliff version="1.2" xmlns="urn:oasis:names:tc:xliff:document:1.2">'
        f'<file original="app/main.html"><body>{body}</body></file></xliff>'
    ).encode()


def xliff_2(units: str) -> bytes:
    return (
        '<xliff version="2.0" xmlns="urn:oasis:names:tc:xliff:document:2.0" srcLang="en" trgLang="mk">'
        f'<file id="f1">{units}</file></xliff>'
    ).encode()


def unit(source: str, target: str) -> str:
    return f'<trans-unit id="a"><source>{source}</source><target>{target}</target></trans-unit>'


def segment(source: str, target: str) -> str:
    return f"<segment><source>{source}</source><target>{target}</target></segment>"


ADD = TextPair("a", "Add", "Додај")


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(xliff_1(unit("Add", "Додај")), [ADD], id="1.2"),
        pytest.param(xliff_2(f'<unit id="a">{segment("Add", "Додај")}</unit>'), [ADD], id="2.0"),
        pytest.param(
            b'<xliff version="1.0"><file><body><trans-unit id="a"><source>Add</source></trans-unit></body>'
            b"</file></xliff>",
            [TextPair("a", "Add", "")],
            id="without-a-namespace-and-a-target",
        ),
        pytest.param(xliff_1(f"<group><group>{unit('Add', 'Додај')}</group></group>"), [ADD], id="groups"),
        pytest.param(
            xliff_1(
                '<trans-unit id="x1" resname="a"><source>Add</source><target>Додај</target></trans-unit>'
            ),
            [ADD],
            id="name-instead-of-id-1.2",
        ),
        pytest.param(
            xliff_2(f'<unit id="x1" name="a">{segment("Add", "Додај")}</unit>'),
            [ADD],
            id="name-instead-of-id-2.0",
        ),
        pytest.param(
            xliff_1(
                '<trans-unit id="a"><source>Add</source><target>Додај</target>'
                "<alt-trans><source>Adds</source><target>Додава</target></alt-trans></trans-unit>"
            ),
            [ADD],
            id="other-suggestions",
        ),
        pytest.param(xliff_1(unit("", "")), [], id="empty-source"),
        pytest.param(
            xliff_1(unit("<![CDATA[<b>Go</b>]]>", "&lt;b>Оди&lt;/b>")),
            [TextPair("a", "<b>Go</b>", "<b>Оди</b>")],
            id="escaped-tags",
        ),
    ],
)
def test_parse(source: bytes, expected: list[TextPair]) -> None:
    assert parse_xliff(source) == expected


def test_several_files_are_named_in_the_key() -> None:
    file = '<file original="{}"><body><trans-unit id="1"><source>{}</source></trans-unit></body></file>'
    source = f"<xliff>{file.format('app/menu.html', 'Add')}{file.format('help.html', 'Open')}</xliff>"
    assert [pair.key for pair in parse_xliff(source.encode())] == ["menu.html#1", "help.html#1"]


@pytest.mark.parametrize(
    "source",
    [
        pytest.param(
            xliff_1('<trans-unit id="a" translate="no"><source>Add</source></trans-unit>'), id="unit-1.2"
        ),
        pytest.param(xliff_1(f'<group translate="no">{unit("Add", "Add")}</group>'), id="group"),
        pytest.param(xliff_2(f'<unit id="a" translate="no">{segment("Add", "Add")}</unit>'), id="unit-2.0"),
    ],
)
def test_texts_that_are_not_for_translation(source: bytes) -> None:
    assert parse_xliff(source) == []


def test_unit_can_be_translatable_inside_a_group_that_is_not() -> None:
    source = xliff_2(
        f'<group id="g" translate="no"><unit id="a" translate="yes">{segment("Add", "Додај")}</unit></group>'
    )
    assert parse_xliff(source) == [ADD]


@pytest.mark.parametrize(
    "source",
    [
        pytest.param(xliff_1('<trans-unit id="a"><source>Add</source></trans-unit>'), id="no-target"),
        pytest.param(xliff_1(unit("Add", "")), id="empty-target"),
        pytest.param(
            xliff_1(
                '<trans-unit id="a"><source>Add</source><target state="needs-translation">Add</target>'
                "</trans-unit>"
            ),
            id="needs-translation",
        ),
        pytest.param(
            xliff_2(f'<unit id="a">{segment("Add", "Додај")}<segment><source>Open</source></segment></unit>'),
            id="one-of-two-segments",
        ),
    ],
)
def test_untranslated(source: bytes) -> None:
    translation = translation_from_xliff(source)
    assert [pair.macedonian for pair in translation.pairs] == [""]
    assert translation.untranslated == 1


def test_translation_that_waits_for_a_review_is_checked() -> None:
    target = '<target state="needs-review-translation">Додај</target>'
    source = xliff_1(f'<trans-unit id="a"><source>Add</source>{target}</trans-unit>')
    assert parse_xliff(source) == [ADD]


@pytest.mark.parametrize(
    ("code", "text"),
    [
        pytest.param('<x id="1"/>', "<x-1/>", id="x"),
        pytest.param('<g id="2">b</g>', "<g-2>b</g-2>", id="g"),
        pytest.param('<g id="2">b<x id="3"/></g>', "<g-2>b<x-3/></g-2>", id="code-in-a-code"),
        pytest.param('<bx id="1"/>b<ex id="2"/>', "<bx-1/>b<ex-2/>", id="bx-and-ex"),
        pytest.param('<ph id="1">%s<sub>alt</sub></ph>', "<ph-1/>", id="ph-1.2"),
        pytest.param('<bpt id="1">[</bpt>b<ept id="1">]</ept>', "<bpt-1/>b<ept-1/>", id="bpt-and-ept"),
        pytest.param('<it id="1" pos="begin">[</it>', "<it-1/>", id="it"),
        pytest.param('<mrk mtype="seg">One.</mrk> <mrk mtype="seg">Two.</mrk>', "One. Two.", id="mrk"),
        pytest.param('<ph id="1" equiv="x"/>', "<ph-1/>", id="ph-2.0"),
        pytest.param('<pc id="1">b</pc>', "<pc-1>b</pc-1>", id="pc"),
        pytest.param('<sc id="1"/>b<ec startRef="1"/>', "<pc-1>b</pc-1>", id="sc-and-ec-are-equal-to-pc"),
        pytest.param('<sc id="1" isolated="yes"/>', "<sc-1/>", id="sc-alone"),
        pytest.param('<ec id="1" isolated="yes"/>', "<ec-1/>", id="ec-alone"),
        pytest.param('<pc id="2" copyOf="1">b</pc>', "<pc-1>b</pc-1>", id="copy-of-a-code"),
        pytest.param('<cp hex="0003"/>', "<cp-0003/>", id="control-character"),
        pytest.param('<sm id="1"/>b<em startRef="1"/>', "b", id="annotation"),
        pytest.param("<b>b</b><br/>", "<b>b</b><br/>", id="html"),
    ],
)
def test_codes(code: str, text: str) -> None:
    (pair,) = parse_xliff(xliff_1(unit(f"a {code} c", f"a {code} c")))
    assert (pair.english, pair.macedonian) == (f"a {text} c", f"a {text} c")


@pytest.mark.parametrize(
    ("source", "target", "message"),
    [
        pytest.param('Hi <x id="1"/> <x id="2"/>', 'Здраво <x id="1"/>', "<x-2>", id="x"),
        pytest.param('<g id="1">Go</g>', "Оди", "<g-1>, </g-1>", id="g"),
        pytest.param('<sc id="1"/>Go<ec startRef="1"/>', '<sc id="1"/>Оди', "<pc-1>, </pc-1>", id="ec"),
        pytest.param('Hi <ph id="1">%s</ph>', "Здраво", "<ph-1>", id="ph"),
    ],
)
def test_missing_code_is_found(source: str, target: str, message: str) -> None:
    (pair,) = parse_xliff(xliff_1(unit(source, target)))
    messages = [finding.message.english for finding in check(pair.english, pair.macedonian)]
    assert messages == [f"missing tags: {message}"]


def test_unit_with_several_segments_is_one_text() -> None:
    source = xliff_2(
        '<unit id="a"><segment><source>One.</source><target order="3">Еден.</target></segment>'
        "<ignorable><source> </source></ignorable>"
        '<segment><source>Two.</source><target order="1">Два.</target></segment></unit>'
    )
    assert parse_xliff(source) == [TextPair("a", "One. Two.", "Два. Еден.")]


@pytest.mark.parametrize(
    ("attribute", "text"),
    [
        pytest.param("", "One two ", id="layout"),
        pytest.param(' xml:space="preserve"', "\n  One\n  two ", id="preserved"),
    ],
)
def test_line_breaks(attribute: str, text: str) -> None:
    source = f'<trans-unit id="a"{attribute}><source>\n  One\n  two </source></trans-unit>'
    assert parse_xliff(xliff_1(source)) == [TextPair("a", text, "")]


@pytest.mark.parametrize(
    ("one", "other"),
    [
        pytest.param("files[0]", "files[1]", id="gettext"),
        pytest.param("%d files|==|plural.one", "%d files|==|plural.other", id="xcstrings"),
        pytest.param(
            "/f:dict/n:dict/one:dict/:string", "/f:dict/n:dict/other:dict/:string", id="stringsdict"
        ),
    ],
)
def test_form_one_is_compared_with_the_text_that_has_the_number(one: str, other: str) -> None:
    units = [
        f'<trans-unit id="{one}"><source>One file</source><target>%d датотека</target></trans-unit>',
        f'<trans-unit id="{other}"><source>%d files</source><target>%d датотеки</target></trans-unit>',
    ]
    assert translation_from_xliff(xliff_1("".join(units))).pairs == [
        TextPair(one, "%d files", "%d датотека"),
        TextPair(other, "%d files", "%d датотеки"),
    ]


def test_other_xml() -> None:
    with pytest.raises(BilingualError, match="there is no <xliff> element"):
        parse_xliff(b"<resources/>")


@pytest.mark.parametrize(
    ("source", "language"),
    [
        pytest.param(xliff_1(unit("Add", "Додај")), "", id="not-given"),
        pytest.param(
            b'<xliff version="1.2"><file target-language="de"><body/></file></xliff>', "de", id="1.2"
        ),
        pytest.param(xliff_2(""), "mk", id="2.0"),
    ],
)
def test_language_of_the_file(source: bytes, language: str) -> None:
    assert translation_from_xliff(source).language == language
