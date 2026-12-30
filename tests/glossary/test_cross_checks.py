from collections.abc import Callable

import pytest

from glossary.checks.cross import check_across_entries
from glossary.findings import Finding, Problem, error, warning
from glossary.model import Entry, Glossary

MARKED_HERE = "'сними' is marked '{level}' here but preferred for 'save' in b.yaml:other"


def test_repeated_id(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry("")
    glossary = Glossary({}, {"a.yaml": (entry, entry), "b.yaml": (entry,)})
    problem = error("duplicate id, first used in a.yaml")
    assert list(check_across_entries(glossary)) == [
        Finding("a.yaml", "save", problem),
        Finding("b.yaml", "save", problem),
    ]


@pytest.mark.parametrize(
    ("level", "other", "expected"),
    [
        pytest.param("error", "mk: Сними", [error(MARKED_HERE.format(level="error"))], id="error"),
        pytest.param("avoid", "mk: сними", [warning(MARKED_HERE.format(level="avoid"))], id="avoid"),
        pytest.param(
            "error",
            "{mk: сними, pos: noun}",
            [error(MARKED_HERE.format(level="error"))],
            id="error, other part of speech",
        ),
        pytest.param("avoid", "{mk: сними, pos: noun}", [], id="avoid, other part of speech"),
        pytest.param(
            "error", "mk: сними / прекини", [error(MARKED_HERE.format(level="error"))], id="part of a pair"
        ),
        pytest.param("error", "{mk: сними, en: record}", [], id="other English word"),
        pytest.param(
            "error",
            "{mk: сними, en: SAVE}",
            [error(MARKED_HERE.format(level="error"))],
            id="English in capitals",
        ),
    ],
)
def test_rejected_here_and_preferred_there(
    make_entry: Callable[[str], Entry], level: str, other: str, expected: list[Problem]
) -> None:
    entry = make_entry(f"rejected: [{{term: сними, level: {level}, why: x}}]")
    other_entry = make_entry(f"{{id: other, {other.strip('{}')}}}")
    glossary = Glossary({}, {"a.yaml": (entry,), "b.yaml": (other_entry,)})
    assert list(check_across_entries(glossary)) == [
        Finding("a.yaml", "save", problem) for problem in expected
    ]


@pytest.mark.parametrize(
    ("reference", "messages"),
    [
        pytest.param("open", [], id="known"),
        pytest.param("opne", ["see: no entry 'opne', did you mean 'open'?"], id="misspelled"),
        pytest.param("zzz", ["see: no entry 'zzz'"], id="unknown"),
        pytest.param("save", ["see: points to itself"], id="itself"),
    ],
)
def test_see(make_entry: Callable[[str], Entry], reference: str, messages: list[str]) -> None:
    entries = (make_entry(f"see: [{reference}]"), make_entry("{id: open, en: open, mk: отвори}"))
    findings = list(check_across_entries(Glossary({}, {"a.yaml": entries})))
    assert findings == [Finding("a.yaml", "save", warning(message)) for message in messages]
