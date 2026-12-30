import pytest

from mktext.findings import BilingualError
from mktext.json_texts import compare_json, parse_json
from mktext.plurals import wrong_form
from mktext.translation import LocatedFinding, TextPair, Translation


@pytest.mark.parametrize(
    ("english", "macedonian", "expected"),
    [
        pytest.param({"a": "Add"}, {"a": "Додај"}, [TextPair("a", "Add", "Додај")], id="same-key"),
        pytest.param(
            {"f_one": "1 file", "f_other": "{{count}} files"},
            {"f_one": "{{count}} датотека", "f_other": "{{count}} датотеки", "f_zero": "Нема датотеки"},
            [
                TextPair("f_one", "{{count}} files", "{{count}} датотека"),
                TextPair("f_other", "{{count}} files", "{{count}} датотеки"),
            ],
            id="one-is-compared-with-the-text-that-has-the-number",
        ),
        pytest.param(
            {"f.one": "One file", "f.other": "Files"},
            {"f.one": "Датотека", "f.other": "Датотеки"},
            [TextPair("f.one", "One file", "Датотека"), TextPair("f.other", "Files", "Датотеки")],
            id="plural-without-a-number",
        ),
        pytest.param(
            {"p_ordinal_other": "{{count}}th"},
            {"p_ordinal_many": "{{count}}-ми", "p_ordinal_other": "{{count}}-ти"},
            [
                TextPair("p_ordinal_many", "{{count}}th", "{{count}}-ми"),
                TextPair("p_ordinal_other", "{{count}}th", "{{count}}-ти"),
            ],
            id="ordinal-form-that-english-does-not-have",
        ),
        pytest.param(
            {"how_many": "How many?"},
            {"how_many": "Колку?"},
            [TextPair("how_many", "How many?", "Колку?")],
            id="key-that-only-looks-like-a-plural",
        ),
    ],
)
def test_compare_json_pairs(
    english: dict[str, str], macedonian: dict[str, str], expected: list[TextPair]
) -> None:
    assert compare_json(english, macedonian) == Translation(expected, [], untranslated=0)


def test_unknown_key_is_a_finding_about_the_file() -> None:
    (located,) = compare_json({}, {"a": "текст"}).findings
    assert located.finding.message.english == "this key is not in the English file"
    assert (located.key, located.pair) == ("a", None)


def test_wrong_plural_form_is_reported_with_its_text() -> None:
    translation = compare_json({"f_other": "Files"}, {"f_few": "Датотеки"})
    assert translation == Translation(
        [], [LocatedFinding("f_few", wrong_form(), TextPair("f_few", "Files", "Датотеки"))], untranslated=1
    )


def test_broken_json() -> None:
    with pytest.raises(BilingualError, match="line 2 column 5") as raised:
        parse_json('{\n"a":}')
    assert raised.value.message.macedonian == "JSON-датотеката е неисправна во ред 2, знак 5"


def test_compare_json_counts_missing_and_empty_texts() -> None:
    translation = compare_json({"a": "Add", "b": "Open", "c": "Close"}, {"a": "Додај", "b": ""})
    assert translation.untranslated == 2
