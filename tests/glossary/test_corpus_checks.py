import json
from collections.abc import Callable
from pathlib import Path

import pytest

from glossary.checks.corpus import check_corpus
from glossary.findings import Finding, warning
from glossary.model import Entry, Glossary, Source

SPLIT_SOURCE = Source(
    title="Split",
    publisher="Team",
    url="https://split.example",
    licence="MIT",
    origin="community",
    era="mixed",
    grade="",
    date="",
    corpus=("part-1", "part-2", "part-3"),
)


def _write_source(folder: Path, name: str, key: str, english: str, macedonian: str) -> None:
    row = {"key": key, "en": english, "mk": macedonian}
    (folder / f"{name}.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("precedent", "is_found"),
    [
        pytest.param("source: app, id: k1, mk: ЗАЧУВАЈ", True, id="by key"),
        pytest.param("source: app, id: Save  File, mk: зачувај", True, id="by English text"),
        pytest.param("source: app, id: k1, mk: сними", False, id="other translation"),
        pytest.param("source: split, id: k3, mk: отвори", True, id="source with several files"),
        pytest.param("source: split, id: k9, mk: отвори", False, id="not in any of several files"),
        pytest.param("source: dictionary, id: x, mk: y", True, id="source outside the corpus"),
    ],
)
def test_check_corpus(
    tmp_path: Path, make_entry: Callable[[str], Entry], precedent: str, is_found: bool
) -> None:
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    _write_source(corpus, "app", "k1", "Save file", "Зачувај")
    _write_source(corpus, "part-1", "k2", "Close", "Затвори")
    _write_source(corpus, "part-2", "k3", "Open", "Отвори")
    entry = make_entry(f"precedents: [{{{precedent}, supports: true}}]")
    findings = list(check_corpus(Glossary({"split": SPLIT_SOURCE}, {"a.yaml": (entry,)}), corpus))
    cited = entry.precedents[0]
    message = f"precedent not in the corpus: {cited.source} {cited.id} = {cited.macedonian}"
    assert findings == ([] if is_found else [Finding("a.yaml", "save", warning(message))])
