import pytest

from mktext.android import AndroidText, compare_android, parse_android
from mktext.findings import BilingualError, Level
from mktext.translation import TextPair, Translation


def resources(content: str) -> list[AndroidText]:
    return parse_android(f"<resources>{content}</resources>".encode())


def compare(english: str, macedonian: str) -> Translation:
    return compare_android(resources(english), resources(macedonian))


def files(**quantities: str) -> str:
    items = "".join(f'<item quantity="{quantity}">{text}</item>' for quantity, text in quantities.items())
    return f'<plurals name="files">{items}</plurals>'


ENGLISH_FILES = files(one="One file", other="%d files")


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        pytest.param('<string name="add">Add</string>', [AndroidText("add", "Add")], id="string"),
        pytest.param(
            '<string-array name="days"><item>Mon</item><item>Tue</item></string-array>',
            [AndroidText("days[0]", "Mon"), AndroidText("days[1]", "Tue")],
            id="string-array",
        ),
        pytest.param(
            ENGLISH_FILES,
            [AndroidText("files", "One file", "one"), AndroidText("files", "%d files", "other")],
            id="plurals",
        ),
        pytest.param(
            '<string name="app" translatable="false">Kadar</string>',
            [AndroidText("app", "Kadar", is_translatable=False)],
            id="not-translatable",
        ),
        pytest.param(
            '<string name="ok"> @android:string/ok </string>',
            [AndroidText("ok", "@android:string/ok", is_translatable=False)],
            id="reference",
        ),
        pytest.param(
            '<string name="tip" product="tablet">Tablet</string><string name="tip">Phone</string>',
            [AndroidText("tip (tablet)", "Tablet"), AndroidText("tip", "Phone")],
            id="product",
        ),
        pytest.param('<color name="red">#f00</color><!-- x -->', [], id="other-resources"),
    ],
)
def test_parse(content: str, expected: list[AndroidText]) -> None:
    assert resources(content) == expected


def test_other_xml() -> None:
    with pytest.raises(BilingualError, match="has to be an Android file"):
        parse_android(b"<xliff/>")


def test_compare_strings() -> None:
    translation = compare(
        '<string name="add">Add</string><string name="open">Open</string><string name="close">Close</string>'
        '<string name="app" translatable="false">Kadar</string><string name="empty"/>',
        '<string name="add">Додај</string><string name="close"/>',
    )
    assert translation == Translation([TextPair("add", "Add", "Додај")], [], untranslated=2)


def test_reference_counts_as_a_translation() -> None:
    translation = compare('<string name="ok">OK</string>', '<string name="ok">@android:string/ok</string>')
    assert translation == Translation([], [], untranslated=0)


def test_unknown_key_is_reported_once() -> None:
    (located,) = compare('<string name="add">Add</string>', files(one="%d", other="%d")).findings
    assert (located.key, located.pair) == ("files", None)
    assert located.finding.message.english == "this key is not in the English file"


def test_form_one_is_compared_with_the_text_that_has_the_number() -> None:
    translation = compare(ENGLISH_FILES, files(one="%d датотека", other="%d датотеки"))
    pairs = [
        TextPair("files [one]", "%d files", "%d датотека"),
        TextPair("files [other]", "%d files", "%d датотеки"),
    ]
    assert translation == Translation(pairs, [], untranslated=0)


@pytest.mark.parametrize("quantity", ["zero", "two", "few", "many"])
def test_form_that_macedonian_does_not_have(quantity: str) -> None:
    translation = compare(
        ENGLISH_FILES, files(one="%d датотека", other="%d датотеки", **{quantity: "%d датотеки"})
    )
    (located,) = translation.findings
    assert located.finding.message.english == "Macedonian has only the forms one and other"
    assert located.pair == TextPair(f"files [{quantity}]", "%d files", "%d датотеки")


@pytest.mark.parametrize(
    ("macedonian", "level", "message"),
    [
        pytest.param(files(one="%d датотека"), Level.ERROR, 'there is no form "other"', id="other"),
        pytest.param(files(other="%d датотеки"), Level.WARNING, 'there is no form "one"', id="one"),
    ],
)
def test_missing_form(macedonian: str, level: Level, message: str) -> None:
    translation = compare(ENGLISH_FILES, macedonian)
    (located,) = translation.findings
    assert (located.key, located.finding.level) == ("files", level)
    assert located.finding.message.english.startswith(message)
    assert translation.untranslated == 1


def test_missing_form_one_is_fine_if_the_english_has_none() -> None:
    assert compare(files(other="%d files"), files(other="%d датотеки")).findings == []
