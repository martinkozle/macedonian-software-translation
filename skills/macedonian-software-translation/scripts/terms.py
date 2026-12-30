#!/usr/bin/env python3
"""Find the glossary terms that occur in an English text.

    python3 scripts/terms.py "Delete this album?" "Sign in"
    python3 scripts/terms.py --file en.json        # .json, .arb, .po, .pot or any text file
    python3 scripts/terms.py --all                 # the whole table

Prints rows of references/terms.tsv: en, part of speech, mk, words not to use, meaning, note.
One English word can have several rows. Choose by part of speech and meaning. A word without a row is not in the glossary.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

from messages import po_entries, use_utf8, visible

TABLE = Path(__file__).resolve().parent.parent / "references" / "terms.tsv"


def inflections(word: str) -> set[str]:
    out = {word, word + "s", word + "es", word + "ed", word + "ing"}
    if word.endswith("e"):
        out |= {word + "d", word[:-1] + "ing"}
    if re.search(r"[^aeiou]y$", word):
        out |= {word[:-1] + "ies", word[:-1] + "ied"}
    if re.search(r"[aeiou][bdgmnprt]$", word):
        out |= {word + word[-1] + "ed", word + word[-1] + "ing"}
    return out


def pattern(lemma: str) -> re.Pattern[str]:
    words = []
    for word in lemma.lower().split():
        longest_first = sorted(inflections(word), key=len, reverse=True)
        words.append("(?:" + "|".join(re.escape(w) for w in longest_first) + ")")
    return re.compile(r"(?<![\w-])" + r"[\s-]+".join(words) + r"(?!\w)", re.I)


def load():
    with open(TABLE, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        r["re"] = (
            pattern(r["en"].rstrip("?!. ")) if r["en"] != "on" else re.compile(r"(?:^|: )on\s*$", re.I | re.M)
        )  # not the preposition
    return rows


def find(rows, text):
    """Rows whose English occurs in the text. A term that occurs only inside a longer one is left out."""
    hits = [(r, [m.span() for m in r["re"].finditer(text)]) for r in rows]
    hits = [(r, spans) for r, spans in hits if spans]
    every = [s for _, spans in hits for s in spans]
    return [
        r for r, spans in hits if not all(any(a <= x and y <= b and b - a > y - x for a, b in every) for x, y in spans)
    ]


def strings(value):
    if isinstance(value, dict):
        for k, v in value.items():
            if not str(k).startswith("@"):  # ARB metadata
                yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, str):
        yield value


def read(file):
    text = Path(file).read_text(encoding="utf-8-sig")
    if file.endswith((".json", ".arb")):
        return list(strings(json.loads(text)))
    if file.endswith((".po", ".pot")):
        return [e[k] for e in po_entries(text) for k in ("msgid", "msgid_plural") if e.get(k)]
    return [text]


def main():
    use_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", nargs="*")
    p.add_argument("--file", action="append", default=[])
    p.add_argument("--all", action="store_true")
    o = p.parse_args()
    if not (o.text or o.file or o.all):
        p.error("give a text, --file or --all")
    rows = load()
    if not o.all:
        try:
            rows = find(rows, "\n\n".join(visible(t) for t in o.text + [t for f in o.file for t in read(f)]))
        except (OSError, ValueError) as e:
            sys.exit(f"cannot read the file: {e}")
    columns = ("en", "pos", "mk", "never", "sense", "note")
    print("\t".join(columns))
    for r in rows:
        print("\t".join(r[k] or "" for k in columns))
    print(f"{len(rows)} rows", file=sys.stderr)


if __name__ == "__main__":
    main()
