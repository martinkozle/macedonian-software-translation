import json
from collections.abc import Callable
from enum import Enum

import pytest

from glossary.model import Confidence, Entry, Era, Glossary, RejectionLevel, SourceKind
from glossary.paths import ROOT


@pytest.mark.parametrize(
    ("allowed", "path"),
    [
        pytest.param(list(Confidence), "confidence", id="confidence"),
        pytest.param(list(RejectionLevel), "rejected items properties level", id="level"),
        pytest.param([Era.BEFORE, Era.AFTER, Era.UNKNOWN], "precedents items properties era", id="era"),
        pytest.param(
            list(SourceKind), "evidence properties by_kind items properties kind", id="kind of source"
        ),
    ],
)
def test_enums_have_the_values_of_the_schema_in_the_same_order(allowed: list[Enum], path: str) -> None:
    node = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))["$defs"]["entry"]["properties"]
    for step in path.split():
        node = node[step]
    assert [value.value for value in allowed] == node["enum"]


def test_terms_rejected_as(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry(
        "rejected: [{term: а, level: error, why: x}, {term: б, level: avoid, why: x},"
        " {term: в, level: error, why: x}]"
    )
    assert [item.term for item in entry.terms_rejected_as(RejectionLevel.ERROR)] == ["а", "в"]
    assert [item.term for item in entry.terms_rejected_as(RejectionLevel.AVOID)] == ["б"]


def test_without_repeated_ids_keeps_the_first(make_entry: Callable[[str], Entry]) -> None:
    first, second, other = make_entry("mk: прв"), make_entry("mk: втор"), make_entry("id: other")
    glossary = Glossary({}, {"a.yaml": (first, second), "b.yaml": (second, other)})
    assert glossary.without_repeated_ids().topics == {"a.yaml": (first,), "b.yaml": (other,)}
    assert list(glossary.entries()) == [first, second, second, other]
