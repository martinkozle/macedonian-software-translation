import pytest

from mktext.findings import BilingualError, Level
from mktext.po import PoEntry, parse_po, translation_from_po
from mktext.translation import TextPair


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param('msgid "Add"\nmsgstr "Додај"\n', [PoEntry("Add", msgstr="Додај")], id="one-entry"),
        pytest.param(
            'msgid "Add"\nmsgstr "Додај"\nmsgid "Open"\nmsgstr "Отвори"',
            [PoEntry("Add", msgstr="Додај"), PoEntry("Open", msgstr="Отвори")],
            id="no-empty-line-between-entries",
        ),
        pytest.param(
            'msgid "Add"\r\nmsgstr ""\r\n"До"\r\n"дај"\r\n',
            [PoEntry("Add", msgstr="Додај")],
            id="several-lines",
        ),
        pytest.param(
            'msgid "%d file"\nmsgid_plural "%d files"\nmsgstr[0] "%d датотека"\nmsgstr[1] "%d датотеки"',
            [
                PoEntry(
                    "%d file",
                    msgid_plural="%d files",
                    msgstr_one="%d датотека",
                    msgstr_other="%d датотеки",
                )
            ],
            id="plural",
        ),
        pytest.param(
            'msgid "Add"\nmsgstr "Додај"\n#, fuzzy\nmsgctxt "menu"\nmsgid "Open"\nmsgstr "Отвори"',
            [PoEntry("Add", msgstr="Додај"), PoEntry("Open", msgstr="Отвори", is_fuzzy=True)],
            id="fuzzy-belongs-to-the-next-entry",
        ),
        pytest.param(r'msgid "a\tb\n\"c\" \\n"' + '\nmsgstr ""', [PoEntry('a\tb\n"c" \\n')], id="escapes"),
        pytest.param(
            'msgid "Hi"\nmsgstr "Здраво!\r\\n"', [PoEntry("Hi", msgstr="Здраво!\r\n")], id="cr-in-a-text"
        ),
        pytest.param('#~ msgid "Old"\n#~ msgstr "Старо"', [], id="obsolete-entry"),
    ],
)
def test_parse_po(text: str, expected: list[PoEntry]) -> None:
    assert parse_po(text) == expected


def test_po_plural_forms() -> None:
    translation = translation_from_po(
        'msgid "One file"\nmsgid_plural "{n} files"\nmsgstr[0] "{n} датотека"\nmsgstr[1] "{n} датотеки"'
    )
    assert translation.pairs == [
        TextPair("One file [0]", "{n} files", "{n} датотека"),
        TextPair("One file [1]", "{n} files", "{n} датотеки"),
    ]


def test_po_counts_fuzzy_and_empty_texts() -> None:
    translation = translation_from_po(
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
    translation = translation_from_po(f'msgid ""\nmsgstr "{header}\\n"\n')
    assert [located.finding.level for located in translation.findings] == [Level.WARNING] * findings


@pytest.mark.parametrize(
    ("text", "line"),
    [
        pytest.param('msgid "Add\nmsgstr "Додај"', 1, id="quote-not-closed"),
        pytest.param('msgid "Add"\nmsgstr "Додај\\"', 2, id="last-quote-escaped"),
        pytest.param('msgid "Add"\n\nnot a po', 3, id="other-text"),
    ],
)
def test_broken_line(text: str, line: int) -> None:
    with pytest.raises(BilingualError, match=f"line {line} is not correct") as raised:
        parse_po(text)
    assert raised.value.message.macedonian.startswith(f"Ред {line} не е исправен")


@pytest.mark.parametrize(
    ("header", "language"),
    [
        pytest.param("Language: mk_MK\\nX: y", "mk_MK", id="given"),
        pytest.param("Language: \\nLanguage-Team: Macedonian", "", id="empty"),
        pytest.param("X: y", "", id="not-given"),
    ],
)
def test_language_of_the_file(header: str, language: str) -> None:
    assert translation_from_po(f'msgid ""\nmsgstr "{header}"\n').language == language
