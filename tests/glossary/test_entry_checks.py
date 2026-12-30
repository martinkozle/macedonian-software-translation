from collections.abc import Callable

import pytest

from glossary.checks.entry import check_entry
from glossary.findings import Problem, error, warning
from glossary.model import Entry

KNOWN_SOURCES = ("dictionary", "app")


def _precedent(more: str) -> str:
    return f"precedents: [{{source: app, id: k1, mk: зачувај, supports: true, {more}}}]"


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        pytest.param("", [], id="good entry"),
        pytest.param("{en: URL, mk: url, keep_english: true}", [], id="kept English"),
        pytest.param(
            "{en: Wi-Fi, mk: ви-фи, keep_english: true}",
            [warning("keep_english is true but mk differs from en")],
            id="kept English is translated",
        ),
        pytest.param(
            "confidence: high",
            [warning("high confidence without a precedent")],
            id="high confidence without a precedent",
        ),
        pytest.param(
            "precedents: [{source: apq, id: k1, mk: а, supports: true}]",
            [error("unknown source 'apq', did you mean 'app'?")],
            id="misspelled source",
        ),
        pytest.param(
            "precedents: [{source: zzz, id: k1, mk: а, supports: true}]",
            [error("unknown source 'zzz'")],
            id="unknown source",
        ),
        pytest.param(
            "rejected: [{term: ' ЗАЧУВАЈ ', level: avoid, why: x}]",
            [error("' ЗАЧУВАЈ ' is both preferred and rejected")],
            id="preferred and rejected",
        ),
        pytest.param(
            "{mk: зачувaј, forms: {plural: Cнимки, invariable: true}}",
            [
                error("mk: 'зачувaј' mixes Cyrillic with the Latin letter(s) a"),
                error("forms.plural: 'Cнимки' mixes Cyrillic with the Latin letter(s) C"),
            ],
            id="mixed scripts",
        ),
        pytest.param(
            "{mk: додај, forms: {user_form: додајте, imperfective: додава}}",
            [warning("forms: verbs.tsv needs both the perfective and the imperfective")],
            id="imperative without a perfective",
        ),
        pytest.param(
            "{mk: следи, forms: {user_form: следете, imperfective: следи}}",
            [],
            id="verb without a perfective",
        ),
    ],
)
def test_check_entry(make_entry: Callable[[str], Entry], fields: str, expected: list[Problem]) -> None:
    assert list(check_entry(make_entry(fields), KNOWN_SOURCES)) == expected


@pytest.mark.parametrize(
    "more",
    [
        "era: before, date: '2022'",
        "era: before, date: '2022-11'",
        "era: before, date: '2022-11-30'",
        "era: after, date: '2022-12'",
        "era: after, date: '2022-12-01'",
        "era: after",
        "era: unknown",
    ],
)
def test_date_that_fits_the_era(make_entry: Callable[[str], Entry], more: str) -> None:
    assert list(check_entry(make_entry(_precedent(more)), KNOWN_SOURCES)) == []


@pytest.mark.parametrize(
    ("more", "message"),
    [
        ("date: '2020'", "a date needs the era before or after"),
        ("era: unknown, date: '2020'", "a date needs the era before or after"),
        ("era: before, date: '2022-12'", "date 2022-12 does not fit the era before"),
        ("era: after, date: '2022-11-30'", "date 2022-11-30 does not fit the era after"),
    ],
)
def test_date_that_does_not_fit_the_era(make_entry: Callable[[str], Entry], more: str, message: str) -> None:
    problems = list(check_entry(make_entry(_precedent(more)), KNOWN_SOURCES))
    assert problems == [error(f"precedent app k1: {message}")]


@pytest.mark.parametrize(
    ("by_kind", "expected"),
    [
        pytest.param(
            "{kind: norm, finding: x, sources: [dictionary]}, {kind: software, finding: x}", [], id="good"
        ),
        pytest.param(
            "{kind: norm, finding: x, sources: [app]}, {kind: norm, finding: y, sources: [app]}",
            [error("evidence: a kind of source occurs twice; put its finding in one place")],
            id="kind occurs twice",
        ),
        pytest.param(
            "{kind: web, finding: x, sources: [app]}, {kind: norm, finding: y, sources: [app]}",
            [warning("evidence: the kinds are not in the order of schema.json")],
            id="wrong order",
        ),
        pytest.param(
            "{kind: norm, finding: x, sources: [apq]}",
            [error("evidence: unknown source 'apq'")],
            id="unknown source",
        ),
        pytest.param(
            "{kind: media, finding: x}",
            [warning("evidence: 'media' names no source")],
            id="no source",
        ),
    ],
)
def test_evidence(make_entry: Callable[[str], Entry], by_kind: str, expected: list[Problem]) -> None:
    entry = make_entry(f"evidence: {{counted: '2026-12-01', by_kind: [{by_kind}]}}")
    assert list(check_entry(entry, KNOWN_SOURCES)) == expected


@pytest.mark.parametrize(
    ("example", "expected"),
    [
        pytest.param("Зачувај „ова“…", [], id="good"),
        pytest.param(
            "Веб  сајт",
            [error("examples[0]: uses 'веб сајт', which this entry marks as an error")],
            id="error",
        ),
        pytest.param("Чувај", [], id="term to avoid"),
        pytest.param(
            "Датотeка",
            [error("examples[0]: 'Датотeка' mixes Cyrillic with the Latin letter(s) e")],
            id="mixed scripts",
        ),
        pytest.param(
            'Зачувај "ова"', [warning("examples[0]: use the quotation marks „ and “")], id="straight quotes"
        ),
        pytest.param(
            "Зачувај „ова”", [warning("examples[0]: use the quotation marks „ and “")], id="English quote"
        ),
        pytest.param("Чека...", [warning("examples[0]: use the single character …")], id="three dots"),
    ],
)
def test_examples(make_entry: Callable[[str], Entry], example: str, expected: list[Problem]) -> None:
    entry = make_entry(
        "rejected: [{term: веб сајт, level: error, why: x}, {term: чувај, level: avoid, why: x}]\n"
        f"examples: [{{en: x, mk: '{example}'}}]"
    )
    assert list(check_entry(entry, KNOWN_SOURCES)) == expected
