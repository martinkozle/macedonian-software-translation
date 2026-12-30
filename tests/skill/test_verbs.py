from __future__ import annotations

import csv

import pytest

from mktext import verbs
from mktext.verbs import Verb


def make_verb(imperfective: str) -> Verb:
    return Verb("додај", "додајте", perfective="додаде", imperfective=imperfective)


def test_table_has_a_full_row_for_each_verb() -> None:
    """The table is strict TSV without empty cells, and a verb has only one row."""
    with verbs.TABLE.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file, delimiter="\t", strict=True))
    assert {len(row) for row in rows} == {4}
    assert all(cell for row in rows for cell in row)
    assert len({row[0] for row in rows}) == len(rows)


def test_load_reads_each_column() -> None:
    add = next(verb for verb in verbs.load() if verb.imperative == "додај")
    assert add == Verb("додај", "додајте", perfective="додаде", imperfective="додава")
    assert add.present_plural == "додадете"


@pytest.mark.parametrize(
    ("imperfective", "imperative"),
    [
        pytest.param("додава", "додавајте", id="а"),
        pytest.param("печати", "печатете", id="и"),
        pytest.param("брише", "бришете", id="е"),
        pytest.param("крие", "кријте", id="е-after-a-vowel"),
    ],
)
def test_lasting_imperative(imperfective: str, imperative: str) -> None:
    assert make_verb(imperfective).lasting_imperative_plural == imperative


def test_verb_without_a_pair() -> None:
    """„Не следете“ is right, for there is no other verb to use."""
    assert not Verb("следи", "следете", perfective="следи", imperfective="следи").has_pair
    assert make_verb("додава").has_pair
