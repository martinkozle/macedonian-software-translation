"""Small made-up glossaries for the tests."""

import json
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

from glossary.load import load_glossary
from glossary.model import Entry
from glossary.paths import ROOT
from glossary.yaml12 import parse_yaml

SOURCES = """
dictionary:
  title: Dictionary
  publisher: Institute
  url: https://dictionary.example
  licence: Free
  origin: professional
  era: before
  grade: A
app:
  title: App | Desktop
  publisher: Team
  url: https://app.example
  licence: MIT
  origin: community
  era: mixed
"""
VERBS = "- {imperative: кликни, imperative_plural: кликнете, perfective: кликне, imperfective: кликнува}\n"
ENTRY = """
id: save
en: save
pos: verb
definition: To keep a file.
mk: зачувај
status: proposed
confidence: medium
reason: The usual word.
precedents: []
decided: null
"""


def _mapping(text: str) -> dict[str, object]:
    data = parse_yaml(text)
    return {str(name): value for name, value in data.items()} if isinstance(data, dict) else {}


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A repository with two sources, one verb, the real schema and no terms."""
    (tmp_path / "terms").mkdir()
    (tmp_path / "sources.yaml").write_text(SOURCES, encoding="utf-8")
    (tmp_path / "verbs.yaml").write_text(VERBS, encoding="utf-8")
    shutil.copy(ROOT / "schema.json", tmp_path)
    return tmp_path


@pytest.fixture
def write_terms(root: Path) -> Callable[[str, list[str]], None]:
    """Write one file in terms/. Each entry is the YAML of the fields that differ from the entry above."""

    def write(file: str, entries: list[str]) -> None:
        items = [{**_mapping(ENTRY), **_mapping(fields)} for fields in entries]
        text = json.dumps(items, ensure_ascii=False)  # JSON is also YAML
        (root / "terms" / file).write_text(text, encoding="utf-8")

    return write


@pytest.fixture
def make_entry(root: Path, write_terms: Callable[[str, list[str]], None]) -> Callable[[str], Entry]:
    """Read a valid entry from the YAML of the fields that differ from the entry above."""

    def make(fields: str) -> Entry:
        write_terms("made.yaml", [fields])
        glossary, findings = load_glossary(root)
        assert findings == []
        return glossary.topics["made.yaml"][0]

    return make
