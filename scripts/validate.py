"""Check the glossary. Usage: uv run scripts/validate.py [--strict] [--corpus DIR] [terms/FILE.yaml ...]

Prints the problems of each file and exits with 1 if there is an error.
--strict   warnings fail too
--corpus   also check that every precedent exists in DIR/<source>.jsonl
Naming files limits the report, not the checks: duplicates are still found across all of terms/.
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from glossary.checks import check_glossary
from glossary.findings import Finding, Severity, count, in_whole_file
from glossary.load import load_glossary
from glossary.model import Glossary
from glossary.paths import ROOT, SOURCES_FILE, VERBS_FILE


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("files", nargs="*")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--corpus")
    options = parser.parse_args(arguments)
    glossary, findings = load_glossary(ROOT)
    findings += check_glossary(glossary, Path(options.corpus) if options.corpus else None)
    requested = [Path(file).name for file in options.files]
    failed = False
    for file in dict.fromkeys(requested or _all_files(glossary, findings)):
        in_file = _findings_in(file, glossary, findings)
        _print_file(file, glossary, in_file)
        failed |= count(in_file, Severity.ERROR) > 0 or (options.strict and bool(in_file))
    print("FAILED" if failed else "OK")
    return 1 if failed else 0


def _all_files(glossary: Glossary, findings: list[Finding]) -> list[str]:
    """The files of the glossary, and "terms/" if a finding is about the folder."""
    return [SOURCES_FILE, VERBS_FILE, *glossary.topics, *(finding.file for finding in findings)]


def _findings_in(file: str, glossary: Glossary, findings: list[Finding]) -> list[Finding]:
    in_file = [finding for finding in findings if finding.file == file]
    if not in_file and file not in (SOURCES_FILE, VERBS_FILE, *glossary.topics):
        return [in_whole_file(file, "no such file in terms/")]
    return in_file


def _print_file(file: str, glossary: Glossary, findings: list[Finding]) -> None:
    if file == SOURCES_FILE:
        size = f"{len(glossary.sources)} sources"
    elif file == VERBS_FILE:
        size = f"{len(glossary.other_verbs)} verbs"
    else:
        size = f"{len(glossary.topics.get(file, ()))} valid entries"
    errors = count(findings, Severity.ERROR)
    warnings = count(findings, Severity.WARNING)
    print(f"{file}: {size}, {errors} errors, {warnings} warnings")
    for finding in findings:
        print(f"  {finding.problem.severity.value:<7} {finding.where}: {finding.problem.text}")


if __name__ == "__main__":
    sys.exit(main())
