#!/usr/bin/env python3
"""Find the glossary terms that occur in an English text.

    python3 scripts/terms.py "Delete this album?" "Sign in"
    python3 scripts/terms.py --file en.json        # .json, .arb, .po, .pot, .xlf, .xliff,
                                                   # Android .xml or any text file
    python3 scripts/terms.py --all                 # the whole table

Prints rows of references/terms.tsv: en, part of speech, mk, words not to use, meaning, note.
One English word can have several rows. Choose by part of speech and meaning. \
A word without a row is not in the glossary.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from mktext import glossary
from mktext.console import use_utf8
from mktext.files import read_english
from mktext.placeholders import visible


@dataclass(frozen=True)
class Options:
    texts: list[str]
    files: list[Path]
    print_all: bool


def parse_options() -> Options:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("text", nargs="*")
    parser.add_argument("--file", action="append", default=[], type=Path)
    parser.add_argument("--all", action="store_true")
    arguments = parser.parse_args()
    if not (arguments.text or arguments.file or arguments.all):
        parser.error("give a text, --file or --all")
    return Options(arguments.text, arguments.file, arguments.all)


def read_files(paths: Sequence[Path]) -> list[str]:
    try:
        return [text for path in paths for text in read_english(path)]
    except (OSError, ValueError) as error:
        sys.exit(f"cannot read the file: {error}")


def main() -> None:
    use_utf8()
    options = parse_options()
    terms = glossary.load()
    if not options.print_all:
        texts = options.texts + read_files(options.files)
        terms = glossary.find(terms, "\n\n".join(visible(text) for text in texts))
    print("\t".join(glossary.COLUMNS))
    for term in terms:
        print("\t".join(term.cells))
    print(f"{len(terms)} rows", file=sys.stderr)


if __name__ == "__main__":
    main()
