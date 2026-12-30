"""The rules that schema.json cannot express."""

from collections.abc import Iterator
from pathlib import Path

from glossary.checks.corpus import check_corpus
from glossary.checks.cross import check_across_entries
from glossary.checks.entry import check_entry
from glossary.checks.sources import check_source
from glossary.findings import Finding
from glossary.model import Glossary


def check_glossary(glossary: Glossary, corpus: Path | None = None) -> Iterator[Finding]:
    """Apply every rule. With the folder of the corpus, also look up the precedents in it."""
    for source_id, source in glossary.sources.items():
        for problem in check_source(source):
            yield Finding("sources.yaml", source_id, problem)
    for file, entries in glossary.topics.items():
        for entry in entries:
            for problem in check_entry(entry, glossary.sources):
                yield Finding(file, entry.id, problem)
    yield from check_across_entries(glossary)
    if corpus:
        yield from check_corpus(glossary, corpus)
