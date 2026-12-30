import pytest

from mktext.findings import Level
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
        pytest.param('#~ msgid "Old"\n#~ msgstr "Старо"', [], id="obsolete-entry"),
    ],
)
def test_parse_po(text: str, expected: list[PoEntry]) -> None:
    assert list(parse_po(text)) == expected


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
