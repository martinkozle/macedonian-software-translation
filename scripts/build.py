"""Write dist/ and the tables of the skill from terms/, sources.yaml and verbs.yaml.

Usage: uv run scripts/build.py [--allow-errors]

mk.tbx         Weblate and other tools; wrong terms are separate entries with the status "forbidden"
weblate.csv    Weblate, for components that cannot take TBX (no flags in this format)
glotpress.csv  GlotPress (WordPress)
GLOSSARY.md    for people
terms.tsv      compact table for language models, written into the skill in skills/
verbs.tsv      forms of verbs for the grammar checks of the skill, written beside terms.tsv
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from glossary.checks import check_glossary
from glossary.exports.delimited import glotpress_csv, skill_tsv, verbs_tsv, weblate_csv
from glossary.exports.markdown import glossary_markdown
from glossary.exports.tbx import tbx
from glossary.findings import Severity, count
from glossary.load import load_glossary
from glossary.model import Glossary
from glossary.paths import ROOT
from glossary.verbs import all_verbs

DIST = Path("dist")
SKILL_REFERENCES = Path("skills/macedonian-software-translation/references")


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--allow-errors", action="store_true", help="build from the valid entries even if the check fails"
    )
    options = parser.parse_args(arguments)
    glossary, findings = load_glossary(ROOT)
    findings += check_glossary(glossary)
    errors = count(findings, Severity.ERROR)
    if errors:
        print(f"validate.py reports {errors} errors", file=sys.stderr)
        if not options.allow_errors:
            return 1
    glossary = glossary.without_repeated_ids()
    (ROOT / DIST).mkdir(exist_ok=True)
    for path, text in exports(glossary).items():
        (ROOT / path).write_text(text, encoding="utf-8")
        print(f"{path}: {len(text.encode()):,} bytes")
    print(f"{len(list(glossary.entries()))} entries from {len(glossary.topics)} files")
    return 0


def exports(glossary: Glossary) -> dict[Path, str]:
    """The text of each generated file, by its path in the repository."""
    entries = sorted(glossary.entries(), key=lambda entry: (entry.english.lower(), entry.id))
    return {
        DIST / "mk.tbx": tbx(entries),
        DIST / "weblate.csv": weblate_csv(entries),
        DIST / "glotpress.csv": glotpress_csv(entries),
        DIST / "GLOSSARY.md": glossary_markdown(glossary),
        SKILL_REFERENCES / "terms.tsv": skill_tsv(entries),
        SKILL_REFERENCES / "verbs.tsv": verbs_tsv(all_verbs(glossary)),
    }


if __name__ == "__main__":
    sys.exit(main())
