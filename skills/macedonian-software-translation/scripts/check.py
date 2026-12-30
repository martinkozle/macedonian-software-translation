#!/usr/bin/env python3
"""Check a Macedonian software translation for mistakes that a script can find.

    python3 scripts/check.py en.json mk.json       # flat or nested JSON, i18next, ARB
    python3 scripts/check.py values/strings.xml values-mk/strings.xml   # Android
    python3 scripts/check.py guide.md guide.mk.md  # Markdown or .txt, paired paragraph by paragraph
    python3 scripts/check.py mk.po                 # gettext
    python3 scripts/check.py mk.xlf                # XLIFF 1.2 or 2.x, also .xliff
    python3 scripts/check.py pairs.tsv             # English <tab> Macedonian, one pair per line
    python3 scripts/check.py --pair "Add" "Додај"
    --errors   print only the errors

In XLIFF, a code such as <x id="1"/> is shown as <x-1>.

error    breaks the message, or is a spelling mistake
warning  often wrong; read the text and decide. A warning can be a false alarm.
term     a word that the glossary does not choose, one line per word. \
If the project always uses that word, keep it.

It cannot tell whether a sentence is good Macedonian or has the right meaning. \
Exit code 1 if there is an error.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from mktext.console import use_utf8
from mktext.files import WHAT_TO_GIVE
from mktext.findings import Level
from mktext.review import Review, review_files, review_pairs
from mktext.translation import LocatedFinding, TextPair


@dataclass(frozen=True)
class Options:
    files: list[Path]
    pairs: list[TextPair]
    only_errors: bool


def parse_options() -> Options:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--pair", nargs=2, action="append", default=[], metavar=("EN", "MK"))
    parser.add_argument("--errors", action="store_true", help="print only the errors")
    arguments = parser.parse_args()
    if not (arguments.files or arguments.pair):
        parser.error(f"{WHAT_TO_GIVE.english}; or --pair")
    pairs = [TextPair(english, english, macedonian) for english, macedonian in arguments.pair]
    return Options(arguments.files, pairs, arguments.errors)


def review(options: Options) -> Review:
    of_pairs = review_pairs(options.pairs)
    if not options.files:
        return of_pairs
    try:
        of_files = review_files(options.files)
    except (OSError, ValueError) as error:
        sys.exit(f"cannot read the files: {error}")
    return Review(
        of_files.checked + of_pairs.checked,
        of_files.untranslated + of_pairs.untranslated,
        of_files.findings + of_pairs.findings,
    )


def short_name(key: str) -> str:
    """The key on one line. The key of a gettext message is its whole English text."""
    return " ".join(key.split())[:80]


def print_findings(findings: Sequence[LocatedFinding], *, only_errors: bool) -> None:
    for located in findings:
        level = located.finding.level
        if level is Level.ERROR or (level is Level.WARNING and not only_errors):
            print(f"{level.value}: {short_name(located.key)}: {located.finding.message.english}")


def group_terms(findings: Sequence[LocatedFinding]) -> dict[str, list[str]]:
    """The names of the texts for each message about a word, the most frequent message first."""
    names: defaultdict[str, list[str]] = defaultdict(list)
    for located in findings:
        if located.finding.level is Level.TERM:
            names[located.finding.message.english].append(short_name(located.key))
    return dict(sorted(names.items(), key=lambda item: -len(item[1])))


def print_terms(terms: dict[str, list[str]]) -> None:
    for message, names in terms.items():
        plural = "s" if len(names) > 1 else ""
        more = " …" if len(names) > 3 else ""
        print(f"term: {message}; {len(names)} text{plural}: {', '.join(names[:3])}{more}")


def main() -> int:
    use_utf8()
    options = parse_options()
    result = review(options)
    terms = group_terms(result.findings)
    print_findings(result.findings, only_errors=options.only_errors)
    if not options.only_errors:
        print_terms(terms)

    count = Counter(located.finding.level for located in result.findings)
    summary = (
        f"{result.checked} texts checked, {count[Level.ERROR]} errors, "
        f"{count[Level.WARNING]} warnings, {len(terms)} words to look at"
    )
    if result.untranslated:
        summary += f", {result.untranslated} without a translation"
    print(summary, file=sys.stderr)
    return 1 if count[Level.ERROR] else 0


if __name__ == "__main__":
    sys.exit(main())
