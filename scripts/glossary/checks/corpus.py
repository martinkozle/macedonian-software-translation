"""Checking that the precedents exist in the working corpus."""

from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from glossary.corpus import read_rows
from glossary.findings import Finding, warning
from glossary.model import Glossary, Precedent, Source
from glossary.text import normalized


class _NamedText(NamedTuple):
    """A Macedonian text with its key in the source, or with the English text in place of the key."""

    name: str
    macedonian: str


def check_corpus(glossary: Glossary, folder: Path) -> Iterator[Finding]:
    texts_of_source = _read_cited_sources(glossary, folder)
    for file, entries in glossary.topics.items():
        for entry in entries:
            for precedent in entry.precedents:
                texts = texts_of_source.get(precedent.source)
                if texts is not None and not _is_in(precedent, texts):
                    text = f"{precedent.source} {precedent.id} = {precedent.macedonian}"
                    yield Finding(file, entry.id, warning(f"precedent not in the corpus: {text}"))


def _read_cited_sources(glossary: Glossary, folder: Path) -> dict[str, set[_NamedText]]:
    """The texts of each cited source that is in the corpus; norms and dictionaries are not."""
    cited = {precedent.source for entry in glossary.entries() for precedent in entry.precedents}
    paths_of_source = {source: _corpus_files(source, glossary.sources, folder) for source in cited}
    return {source: _read_texts(paths) for source, paths in paths_of_source.items() if paths}


def _corpus_files(source_id: str, sources: dict[str, Source], folder: Path) -> list[Path]:
    """A source is one file in the corpus, unless its 'corpus' field names others."""
    source = sources.get(source_id)
    names = source.corpus if source and source.corpus else (source_id,)
    paths = [folder / f"{name}.jsonl" for name in names]
    return [path for path in paths if path.exists()]


def _read_texts(paths: list[Path]) -> set[_NamedText]:
    texts: set[_NamedText] = set()
    for path in paths:
        for row in read_rows(path):
            macedonian = normalized(row.macedonian)
            texts.add(_NamedText(row.key, macedonian))
            # Glossary sources have the key "term" everywhere; there the English word identifies the row.
            texts.add(_NamedText(normalized(row.english), macedonian))
    return texts


def _is_in(precedent: Precedent, texts: set[_NamedText]) -> bool:
    macedonian = normalized(precedent.macedonian)
    names = (precedent.id, normalized(precedent.id))
    return any(_NamedText(name, macedonian) in texts for name in names)
