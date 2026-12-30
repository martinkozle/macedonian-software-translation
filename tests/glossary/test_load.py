from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest

from glossary.findings import Finding, error, in_whole_file
from glossary.load import load_glossary
from glossary.model import Source, Verb

UNDECIDED = "decided: status 'reviewed' needs by and on; every other status needs null"


@pytest.mark.parametrize(
    ("fields", "messages"),
    [
        pytest.param(
            "{colour: red, size: 1}",
            ["Additional properties are not allowed ('colour', 'size' were unexpected)"],
            id="unknown fields",
        ),
        pytest.param(
            "{status: done, confidence: sure}",
            [
                "confidence: 'sure' is not one of ['high', 'medium', 'low']",
                "status: 'done' is not one of ['proposed', 'reviewed', 'disputed']",
            ],
            id="unknown values, sorted by field",
        ),
        pytest.param("mk: ' '", [r"mk: ' ' does not match '\\S'"], id="blank text"),
        pytest.param(
            "rejected: [{term: а, level: no, why: x}]",
            ["rejected.0.level: 'no' is not one of ['error', 'avoid']"],
            id="place inside a list",
        ),
        pytest.param("status: reviewed", [UNDECIDED], id="reviewed without a decision"),
        pytest.param("decided: {by: M, on: 2026-01-01}", [UNDECIDED], id="decided but only proposed"),
        pytest.param(
            "{status: reviewed, decided: {by: M}}",
            ["decided: {'by': 'M'} is not valid under any of the given schemas"],
            id="decision without a date",
        ),
    ],
)
def test_entry_that_does_not_fit_the_schema(
    root: Path, write_terms: Callable[[str, list[str]], None], fields: str, messages: list[str]
) -> None:
    write_terms("a.yaml", [fields, "id: good"])
    glossary, findings = load_glossary(root)
    assert findings == [Finding("a.yaml", "save", error(message)) for message in messages]
    assert [entry.id for entry in glossary.topics["a.yaml"]] == ["good"]


def test_missing_fields_and_id(root: Path) -> None:
    (root / "terms" / "a.yaml").write_text("- {en: save}\n", encoding="utf-8")
    findings = load_glossary(root).findings
    assert {finding.where for finding in findings} == {"entry 1"}
    assert findings[0].problem == error("'id' is a required property")
    assert len(findings) == 9


def test_long_message_keeps_only_its_end(root: Path, write_terms: Callable[[str, list[str]], None]) -> None:
    long_date = "9" * 300
    write_terms(
        "a.yaml", [f"precedents: [{{source: app, id: k, mk: а, supports: true, date: '{long_date}'}}]"]
    )
    (finding,) = load_glossary(root).findings
    place, message = finding.problem.text.split(": ", 1)
    assert place == "precedents.0.date"
    assert len(message) == 160
    assert message.endswith(r"does not match '^\\d{4}(-\\d{2}(-\\d{2})?)?$'")


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param("id: save\n", "expected a list of entries", id="mapping"),
        pytest.param("", "expected a list of entries", id="empty file"),
        pytest.param("[]", "expected a list of entries", id="empty list"),
        pytest.param(
            "- id: a\n  id: b\n",
            "does not parse: duplicate key 'id' in \"<unicode string>\", line 2, column 3: id: b ^",
            id="duplicate key",
        ),
    ],
)
def test_file_without_entries(root: Path, text: str, message: str) -> None:
    (root / "terms" / "a.yaml").write_text(text, encoding="utf-8")
    glossary, findings = load_glossary(root)
    assert findings == [in_whole_file("a.yaml", message)]
    assert glossary.topics == {"a.yaml": ()}


@pytest.mark.parametrize("item", ["text", "5", "[a]"])
def test_item_that_is_no_mapping(root: Path, item: str) -> None:
    (root / "terms" / "a.yaml").write_text(f"- {item}\n", encoding="utf-8")
    findings = load_glossary(root).findings
    assert [finding.where for finding in findings] == ["entry 1"]
    assert findings[0].problem.text.endswith("is not of type 'object'")


def test_no_term_files(root: Path) -> None:
    assert load_glossary(root).findings == [in_whole_file("terms/", "no term files found")]


def test_sources(root: Path) -> None:
    text = "a: {title: 2017, publisher: P, corpus: [x, y]}\nb: {corpus: z}\nc: text\n"
    (root / "sources.yaml").write_text(text, encoding="utf-8")
    empty = Source(
        title="", publisher="", url="", licence="", origin="", era="", grade="", date="", corpus=()
    )
    assert load_glossary(root).glossary.sources == {
        "a": replace(empty, title="2017", publisher="P", corpus=("x", "y")),
        "b": replace(empty, corpus=("z",)),
        "c": empty,
    }


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param("- a\n", "expected a mapping of source ids", id="list"),
        pytest.param("", "expected a mapping of source ids", id="empty file"),
        pytest.param(
            "a: {}\na: {}\n",
            "duplicate key 'a' in \"<unicode string>\", line 2, column 1: a: {} ^",
            id="duplicate key",
        ),
    ],
)
def test_broken_sources_file(
    root: Path, write_terms: Callable[[str, list[str]], None], text: str, message: str
) -> None:
    write_terms("a.yaml", [""])
    (root / "sources.yaml").write_text(text, encoding="utf-8")
    glossary, findings = load_glossary(root)
    assert findings == [in_whole_file("sources.yaml", message)]
    assert glossary.sources == {}


def test_verbs(root: Path) -> None:
    text = (
        "- {imperative: купи, imperative_plural: купете, perfective: купи, imperfective: купува}\n"
        "- {imperative: купи се, imperative_plural: купете, perfective: купи}\n"
    )
    (root / "verbs.yaml").write_text(text, encoding="utf-8")
    glossary, findings = load_glossary(root)
    assert glossary.other_verbs == (Verb("купи", "купете", perfective="купи", imperfective="купува"),)
    assert [(finding.file, finding.where) for finding in findings[:2]] == [("verbs.yaml", "entry 2")] * 2


def test_missing_sources_file(root: Path) -> None:
    (root / "sources.yaml").unlink()
    finding = load_glossary(root).findings[0]
    assert finding.file == "sources.yaml"
    assert "No such file" in finding.problem.text
