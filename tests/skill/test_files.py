import json
from pathlib import Path

import pytest

from mktext import files
from mktext.findings import BilingualError
from mktext.translation import TextPair, Translation

XLIFF = """\
<xliff version="1.2"><file original="x"><body>
<trans-unit id="add"><source>Add</source><target>Додај</target></trans-unit>
</body></file></xliff>
"""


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


def test_android(tmp_path: Path) -> None:
    english, macedonian = tmp_path / "strings.xml", tmp_path / "strings-mk.XML"
    english.write_text('<resources><string name="add">Add</string></resources>', encoding="utf-8")
    macedonian.write_text('<resources><string name="add">Додај</string></resources>', encoding="utf-8")
    assert files.read_translation([english, macedonian]).pairs == [TextPair("add", "Add", "Додај")]


@pytest.mark.parametrize(
    "names",
    [
        pytest.param(("en.md", "mk.md"), id="markdown"),
        pytest.param(("en.txt", "mk.txt"), id="text"),
        pytest.param(("en.MARKDOWN", "mk.txt"), id="different-endings"),
    ],
)
def test_prose(tmp_path: Path, names: tuple[str, str]) -> None:
    english, macedonian = (tmp_path / name for name in names)
    english.write_bytes(b"# Add\r\n\r\nOpen the\r\nalbum")
    macedonian.write_bytes("# Додај\r\n\r\nОтвори го\r\nалбумот".encode())
    assert files.read_translation([english, macedonian]).pairs == [
        TextPair("line 1", "Add", "Додај"),
        TextPair("line 3", "Open the album", "Отвори го албумот"),
    ]


@pytest.mark.parametrize("name", ["mk.xlf", "mk.xliff"])
def test_xliff(tmp_path: Path, name: str) -> None:
    path = tmp_path / name
    path.write_text(XLIFF, encoding="utf-8")
    assert files.read_translation([path]).pairs == [TextPair("add", "Add", "Додај")]


def test_file_in_another_encoding(tmp_path: Path) -> None:
    path = tmp_path / "mk.po"
    path.write_text("Додај", encoding="cp1251")
    with pytest.raises(BilingualError) as raised:
        files.read_translation([path])
    assert raised.value.message.macedonian == "Датотеката не е кодирана во UTF-8"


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
        pytest.param(["mk.docx"], id="unknown-type"),
        pytest.param(["en.json", "mk.xml"], id="different-types"),
        pytest.param(["en.xlf", "mk.xlf"], id="two-xliff-files"),
        pytest.param(["mk.md"], id="one-markdown-file"),
        pytest.param(["en.md", "mk.json"], id="markdown-and-json"),
        pytest.param([], id="no-file"),
    ],
)
def test_read_translation_rejects_other_files(names: list[str]) -> None:
    with pytest.raises(ValueError, match=r"give one \.po"):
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
        pytest.param("mk.xlf", XLIFF, ["Add"], id="xliff"),
        pytest.param(
            "strings.xml",
            '<resources><string name="a">Add</string>'
            '<string name="b" translatable="false">x</string></resources>',
            ["Add"],
            id="android",
        ),
        pytest.param("EN.JSON", '{"a": "Add"}', ["Add"], id="upper-case-ending"),
        pytest.param("notes.txt", "Add\nOpen", ["Add\nOpen"], id="text"),
    ],
)
def test_read_english(tmp_path: Path, name: str, text: str, expected: list[str]) -> None:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    assert files.read_english(path) == expected


def test_line_ends_of_windows(tmp_path: Path) -> None:
    path = tmp_path / "notes.txt"
    path.write_bytes(b"Add\r\nOpen")
    assert files.read_english(path) == ["Add\nOpen"]


def test_files_of_different_translations(tmp_path: Path) -> None:
    english, macedonian = tmp_path / "en.json", tmp_path / "mk.json"
    english.write_text('{"a": "Add"}', encoding="utf-8")
    macedonian.write_text('{"b": "Додај"}', encoding="utf-8")
    with pytest.raises(BilingualError, match="no key in common"):
        files.read_translation([english, macedonian])


@pytest.mark.parametrize(
    ("name", "text"),
    [
        pytest.param("mk.po", 'msgid ""\nmsgstr "Language: mk"', id="po-with-a-header-only"),
        pytest.param("mk.po", "", id="empty-po"),
        pytest.param("mk.tsv", "\n", id="empty-tsv"),
        pytest.param("mk.xlf", '<xliff version="1.2"/>', id="xliff-without-units"),
    ],
)
def test_file_without_texts(tmp_path: Path, name: str, text: str) -> None:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    with pytest.raises(BilingualError, match="has no texts"):
        files.read_translation([path])
