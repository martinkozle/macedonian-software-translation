"""Reading the working corpus, which is not in this repository: one <source>.jsonl for each source."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from glossary.fields import Fields


class CorpusRow(NamedTuple):
    """One English text and its translation."""

    key: str
    english: str
    macedonian: str
    origin: str


def read_jsonl(path: Path) -> Iterator[Fields]:
    with path.open(encoding="utf-8") as file:
        for line in file:
            yield Fields(json.loads(line))


def read_rows(path: Path) -> Iterator[CorpusRow]:
    for fields in read_jsonl(path):
        yield CorpusRow(fields.text("key"), fields.text("en"), fields.text("mk"), fields.text("origin"))
