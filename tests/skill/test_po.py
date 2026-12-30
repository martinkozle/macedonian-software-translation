import pytest

from mktext.po import PoEntry, parse_po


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
