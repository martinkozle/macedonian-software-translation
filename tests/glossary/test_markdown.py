from collections.abc import Callable
from dataclasses import replace

import pytest

from glossary.exports.markdown import KIND_NAMES, glossary_markdown
from glossary.model import Entry, Glossary, Source, SourceKind

SOURCES = {
    "app": Source(
        title="App | Desktop",
        publisher="Team",
        url="https://app.example/a b",
        licence="MIT",
        origin="community",
        era="mixed",
        grade="",
        date="",
        corpus=(),
    ),
    "book": Source(
        title="Book",
        publisher="Press",
        url="https://book.example",
        licence="Free",
        origin="professional",
        era="before",
        grade="A",
        date="2015",
        corpus=(),
    ),
}


def _entry_section(entry: Entry) -> list[str]:
    """The lines about the entry below its definition."""
    lines = glossary_markdown(Glossary(SOURCES, {"a.yaml": (entry,)})).splitlines()
    return lines[lines.index("To keep a file.") + 2 : lines.index("## Sources") - 1]


def test_contents_and_summary_table(make_entry: Callable[[str], Entry]) -> None:
    rejected = "rejected: [{term: сними, level: avoid, why: x}, {term: 'сејв|а', level: error, why: x}]"
    save, open_file = make_entry(rejected), make_entry("{id: open.file, en: Open, mk: отвори}")
    text = glossary_markdown(Glossary(SOURCES, {"files-and-transfer.yaml": (save, open_file), "b.yaml": ()}))
    assert "- [Files and transfer](#files-and-transfer) (2)\n- [B](#b) (0)\n- [Sources](#sources)\n" in text
    assert (
        "## Files and transfer\n\n"
        "| English | | Macedonian | Do not use | Status |\n"
        "|---|---|---|---|---|\n"
        "| [Open](#term-open-file) | verb | **отвори** |  | proposed |\n"
        "| [save](#term-save) | verb | **зачувај** | сејв\\|а, сними | proposed |\n"
        "\n"
        '<a id="term-open-file"></a>\n\n### Open (verb): отвори\n\nTo keep a file.\n'
    ) in text


def test_short_entry(make_entry: Callable[[str], Entry]) -> None:
    assert _entry_section(make_entry("")) == [
        "- Why: The usual word.",
        "- Status: proposed; confidence: medium",
    ]


def test_full_entry(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry(
        """
        forms: {plural: зачувајте}
        context: Buttons
        rejected: [{term: сними, level: avoid, why: Old.}, {term: сејв, level: error, why: English.}]
        examples: [{en: Save it, mk: зачувај го, where: button}, {en: Saved, mk: зачувано}]
        evidence:
          counted: '2026-12-01'
          by_kind:
            - {kind: norm, finding: Has it., sources: [book, lost]}
            - {kind: software, finding: Most.}
        see: [save, missing]
        status: reviewed
        decided: {by: Martin, on: 2026-12-28}
        """
    )
    assert _entry_section(entry) == [
        "- Forms: plural: зачувајте",
        "- Why: The usual word.",
        "- Context: Buttons",
        "- Evidence by kind of source, read on 2026-12-01:",
        "  - Dictionaries and orthography: Has it. ([Book](#source-book), [lost](#source-lost))",
        "  - Software: Most.",
        "- **Not used**: сними. Old.",
        "- **Wrong**: сејв. English.",
        "- Example (button): Save it → зачувај го",
        "- Example: Saved → зачувано",
        "- See also: [save](#term-save)",
        "- Status: reviewed, decided by Martin on 2026-12-28; confidence: medium",
    ]


@pytest.mark.parametrize(
    ("precedent", "expected"),
    [
        ("source: book, era: before, date: '2016-02'", "✓ [Book](#source-book) а (by 2016)"),
        ("source: book, era: before", "✓ [Book](#source-book) а (before 2022-12)"),
        ("source: book, era: after", "✓ [Book](#source-book) а (**after 2022-11**)"),
        ("source: book, era: unknown", "✓ [Book](#source-book) а (undated)"),
        ("source: book", "✓ [Book](#source-book) а"),
        ("source: lost", "✓ [lost](#source-lost) а"),
        ("source: academic, note: A thesis", "✓ [A thesis](https://eprints.ugd.edu.mk/3/) а"),
        ("source: academic", "✓ [academic work](https://eprints.ugd.edu.mk/3/) а"),
    ],
)
def test_citation(make_entry: Callable[[str], Entry], precedent: str, expected: str) -> None:
    entry = make_entry(f"precedents: [{{id: 'ugd:3', mk: а, supports: true, {precedent}}}]")
    assert f"- Precedents: {expected}" in _entry_section(entry)


def test_citations_that_disagree(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry("precedents: [{source: book, id: k, mk: а, supports: true}]")
    against = replace(entry.precedents[0], macedonian="б", supports=False)
    line = "- Precedents: ✓ [Book](#source-book) а; ✗ [Book](#source-book) б"
    assert line in _entry_section(replace(entry, precedents=(*entry.precedents, against)))


def test_sources_table() -> None:
    lines = glossary_markdown(Glossary(SOURCES, {})).splitlines()
    assert lines[lines.index("## Sources") + 2 :] == [
        "| Source | Publisher | Origin | Written | Grade | Licence |",
        "|---|---|---|---|---|---|",
        '| <a id="source-app"></a>[App \\| Desktop](https://app.example/a%20b)'
        " | Team | community | both |  | MIT |",
        '| <a id="source-book"></a>[Book](https://book.example) | Press | professional | 2015 | A | Free |',
    ]


def test_every_kind_of_source_has_a_name() -> None:
    assert set(KIND_NAMES) == set(SourceKind)
