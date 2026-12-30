from __future__ import annotations

import csv
from pathlib import Path

import pytest

from mktext import glossary
from mktext.glossary import Term
from mktext.placeholders import visible

REPOSITORY = Path(__file__).resolve().parents[2]


def make_term(english: str) -> Term:
    return Term(english, part_of_speech="noun", macedonian="превод", never="", sense="", note="")


@pytest.mark.parametrize(
    "path",
    [
        pytest.param(glossary.TABLE, id="terms.tsv"),
        pytest.param(REPOSITORY / "counts.tsv", id="counts.tsv"),
    ],
)
def test_table_is_strict_tsv(path: Path) -> None:
    """GitHub shows a table only if the quoting is right and all rows have the same length."""
    with path.open(encoding="utf-8", newline="") as file:
        lengths = {len(row) for row in csv.reader(file, delimiter="\t", strict=True)}
    assert len(lengths) == 1


def test_table_has_the_expected_columns() -> None:
    with glossary.TABLE.open(encoding="utf-8", newline="") as file:
        assert next(csv.reader(file, delimiter="\t")) == list(glossary.COLUMNS)


def test_load_reads_each_column(terms: tuple[Term, ...]) -> None:
    accept = next(term for term in terms if term.english == "accept")
    assert (accept.part_of_speech, accept.macedonian, accept.rejected_words) == (
        "verb",
        "прифати",
        ["потврди"],
    )


def test_cells_have_the_order_of_the_columns() -> None:
    term = Term("add", "verb", "додај", "стави; внеси", "to a list", "short")
    assert term.cells == ("add", "verb", "додај", "стави; внеси", "to a list", "short")
    assert term.rejected_words == ["стави", "внеси"]


@pytest.mark.parametrize(
    ("english", "text"),
    [
        pytest.param("album", "Deleted 3 albums", id="plural"),
        pytest.param("delete", "Deleting…", id="verb-in-e"),
        pytest.param("copy", "Copied", id="verb-in-y"),
        pytest.param("log in", "Logging in", id="doubled-letter"),
        pytest.param("sign in", "Sign-in failed", id="hyphen"),
        pytest.param("are you sure?", "Are you sure you want to leave", id="question-mark-in-the-term"),
        pytest.param("on", "Wi-Fi: On", id="on-as-a-state"),
    ],
)
def test_find(english: str, text: str) -> None:
    term = make_term(english)
    assert glossary.find([term], text) == [term]


@pytest.mark.parametrize(
    ("english", "text"),
    [
        pytest.param("album", "zzz", id="other-word"),
        pytest.param("add", "Address", id="part-of-a-word"),
        pytest.param("mail", "e-mail", id="part-of-a-compound"),
        pytest.param("on", "Log on to the server", id="on-as-a-preposition"),
    ],
)
def test_find_nothing(english: str, text: str) -> None:
    assert glossary.find([make_term(english)], text) == []


def test_find_prefers_the_longer_term() -> None:
    access, remote_access = make_term("access"), make_term("remote access")
    assert glossary.find([access, remote_access], "Enable remote access") == [remote_access]
    assert glossary.find([access, remote_access], "Remote access needs access") == [access, remote_access]


def test_find_in_the_real_glossary(terms: tuple[Term, ...]) -> None:
    assert "албум" in [term.macedonian for term in glossary.find(terms, "Deleted 3 albums")]


def test_syntax_of_a_message_has_no_terms(terms: tuple[Term, ...]) -> None:
    text = visible("{count, plural, one {#} other {# {query}}} %s <link>x</link>")
    assert glossary.find(terms, text) == []
