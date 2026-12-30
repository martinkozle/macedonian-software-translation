import json
from pathlib import Path

import pytest

from mktext import files
from mktext.files import TextPair, Translation
from mktext.findings import Finding, Level, LocatedFinding


def error(key: str, message: str) -> LocatedFinding:
    return LocatedFinding(key, Finding(Level.ERROR, message))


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
    assert files.compare_json(english, macedonian) == Translation(expected, [], untranslated=0)


@pytest.mark.parametrize(
    ("english", "key", "message"),
    [
        pytest.param({}, "a", "this key is not in the English file", id="unknown-key"),
        pytest.param(
            {"f_other": "Files"}, "f_few", "Macedonian has only the forms one and other", id="wrong-form"
        ),
    ],
)
def test_compare_json_reports_wrong_keys(english: dict[str, str], key: str, message: str) -> None:
    assert files.compare_json(english, {key: "текст"}).findings == [error(key, message)]


def test_compare_json_counts_missing_and_empty_texts() -> None:
    translation = files.compare_json({"a": "Add", "b": "Open", "c": "Close"}, {"a": "Додај", "b": ""})
    assert translation.untranslated == 2


def test_nested_json_and_arb(tmp_path: Path) -> None:
    english, macedonian = tmp_path / "en.json", tmp_path / "mk.arb"
    english.write_text('{"a": {"b": "Add"}, "list": ["Open", 1, null]}', encoding="utf-8-sig")
    macedonian.write_text(
        json.dumps({"a": {"b": "Додај", "@b": {"description": "x"}}, "list": ["Отвори"]}), encoding="utf-8"
    )
    assert files.read_translation([english, macedonian]).pairs == [
        TextPair("a.b", "Add", "Додај"),
        TextPair("list.0", "Open", "Отвори"),
    ]


def test_po_plural_forms() -> None:
    translation = files.translation_from_po(
        'msgid "One file"\nmsgid_plural "{n} files"\nmsgstr[0] "{n} датотека"\nmsgstr[1] "{n} датотеки"'
    )
    assert translation.pairs == [
        TextPair("One file [0]", "{n} files", "{n} датотека"),
        TextPair("One file [1]", "{n} files", "{n} датотеки"),
    ]


def test_po_counts_fuzzy_and_empty_texts() -> None:
    translation = files.translation_from_po(
        '#, fuzzy\nmsgid "Add"\nmsgstr "Додади"\n\nmsgid "Open"\nmsgstr ""\n\nmsgid "OK"\nmsgstr "Во ред"\n'
    )
    assert translation.untranslated == 2
    assert [pair.key for pair in translation.pairs if pair.macedonian] == ["OK"]


@pytest.mark.parametrize(
    ("header", "findings"),
    [
        pytest.param("Plural-Forms: nplurals=3; plural=0;", 1, id="wrong-rule"),
        pytest.param("Plural-Forms: nplurals=2; plural=(n != 1);", 1, id="english-rule"),
        pytest.param("Plural-Forms: nplurals=2; plural=(n%10==1 && n % 100 != 11) ? 0 : 1;", 0, id="right"),
        pytest.param("Language: mk", 0, id="no-rule"),
    ],
)
def test_po_header(header: str, findings: int) -> None:
    translation = files.translation_from_po(f'msgid ""\nmsgstr "{header}\\n"\n')
    assert [located.finding.level for located in translation.findings] == [Level.WARNING] * findings


def test_tsv() -> None:
    translation = files.translation_from_tsv("Add\tДодај\n\nOpen\t\n")
    assert translation == Translation(
        [TextPair("Add", "Add", "Додај"), TextPair("Open", "Open", "")], [], untranslated=1
    )


def test_tsv_without_a_tab() -> None:
    with pytest.raises(ValueError, match="no tab in line 3"):
        files.translation_from_tsv("Add\tДодај\n\nOpen\n")


@pytest.mark.parametrize(
    "names",
    [
        pytest.param(["mk.po", "mk.po"], id="two-po-files"),
        pytest.param(["mk.json"], id="one-json-file"),
        pytest.param(["mk.xliff"], id="unknown-type"),
    ],
)
def test_read_translation_rejects_other_files(names: list[str]) -> None:
    with pytest.raises(ValueError, match="give two JSON files"):
        files.read_translation([Path(name) for name in names])


@pytest.mark.parametrize(
    ("name", "text", "expected"),
    [
        pytest.param("en.json", '{"a": {"b": "Add"}, "@a": "x", "c": ["Open"]}', ["Add", "Open"], id="json"),
        pytest.param(
            "en.pot",
            'msgid ""\nmsgstr "x"\n\nmsgid "file"\nmsgid_plural "files"\nmsgstr[0] ""\n',
            ["file", "files"],
            id="pot",
        ),
        pytest.param("EN.JSON", '{"a": "Add"}', ["Add"], id="upper-case-ending"),
        pytest.param("notes.txt", "Add\nOpen", ["Add\nOpen"], id="text"),
    ],
)
def test_read_english(tmp_path: Path, name: str, text: str, expected: list[str]) -> None:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    assert files.read_english(path) == expected
