"""Recount the evidence. Usage:
  uv run scripts/count.py --corpus DIR '<english regex>' ['<macedonian regex>']
                          [--label] [--from google] [--show]
  uv run scripts/count.py --corpus DIR --check

Prints projects/strings with Macedonian text that is shown to be from before December 2022.
--label  both sides must match in full (buttons, titles, column names);
         without it the regex may match inside a string
--from   count only one publisher: google, microsoft, mozilla,
         professional (these and the 2009 government list)
--show   list the projects
--check  recount every row of counts.tsv, the numbers quoted in terms/, and exit with 1 if one has changed

One project counts once: all of Android is one, and so are Chrome with ChromeOS, Mozilla, Wikimedia,
WordPress, Nextcloud with ownCloud, KDE 3 and 4, GNOME with MATE, OpenStreetMap, and Signal.
Academic works are not counted here.
DIR holds one <source>.jsonl per source and dates.jsonl, which says when each text was written.
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from glossary.counting import (
    ALL_PUBLISHERS,
    PROJECTS_OF_PUBLISHER,
    Query,
    Scope,
    Translation,
    count,
    load_old_translations,
    read_recorded_counts,
)
from glossary.paths import ROOT


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("english", nargs="?")
    parser.add_argument("macedonian", nargs="?", default="")
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--label", action="store_true")
    parser.add_argument(
        "--from", dest="publisher", choices=[ALL_PUBLISHERS, *PROJECTS_OF_PUBLISHER], default=ALL_PUBLISHERS
    )
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args(arguments)
    translations = load_old_translations(Path(options.corpus))
    if options.check:
        return _check_recorded_counts(translations)
    if not options.english:
        parser.error("give an English regex or --check")
    scope = Scope.LABEL if options.label else Scope.TEXT
    found = count(translations, Query(options.english, options.macedonian, scope, options.publisher))
    print(f"{len(found)} projects, {found.total()} strings")
    if options.show:
        print(", ".join(f"{project} {strings}" for project, strings in found.most_common()))
    return 0


def _check_recorded_counts(translations: list[Translation]) -> int:
    recorded_counts = read_recorded_counts(ROOT / "counts.tsv")
    changed = 0
    for recorded in recorded_counts:
        found = count(translations, recorded.query)
        if (len(found), found.total()) != (recorded.projects, recorded.strings):
            changed += 1
            print(
                f"{recorded.entry}: {recorded.query.macedonian or '(all)'}"
                f" was {recorded.projects}/{recorded.strings}, is {len(found)}/{found.total()}"
            )
    print(f"{len(recorded_counts)} rows, {changed} changed")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
