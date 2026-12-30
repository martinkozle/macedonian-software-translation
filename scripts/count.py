# /// script
# requires-python = ">=3.10"
# ///
"""Recount the evidence. Usage:
  uv run scripts/count.py --corpus DIR '<english regex>' ['<macedonian regex>'] [--label] [--from google] [--show]
  uv run scripts/count.py --corpus DIR --check

Prints projects/strings with Macedonian text that is shown to be from before December 2022.
--label  both sides must match in full (buttons, titles, column names); without it the regex may match inside a string
--from   count only one publisher: google, microsoft, mozilla, professional (these and the 2009 government list)
--show   list the projects
--check  recount every row of counts.tsv, the numbers quoted in terms/, and exit with 1 if one has changed

One project counts once: all of Android is one, and so are Chrome with ChromeOS, Mozilla, Wikimedia, WordPress, Nextcloud
with ownCloud, KDE 3 and 4, GNOME with MATE, OpenStreetMap, and Signal. Academic works are not counted here.
DIR holds one <source>.jsonl per source and dates.jsonl, which says when each text was written.
"""

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = [
    ("android", "aosp androidx material-components-android"),
    ("chrome", "chromium"),
    ("mozilla", "firefox thunderbird mozilla"),
    ("wikimedia", "mediawiki wikipedia commons-android"),
    ("wordpress", "wordpress"),
    ("nextcloud", "nextcloud owncloud"),
    ("kde", "kde"),
    ("gnome", "gnome mate"),
    ("openstreetmap", "openstreetmap osm-id"),
    ("signal", "signal"),
    ("microsoft", "microsoft"),
    ("government", "mio-poimnik"),
]
GROUPS = {
    "google": {"android", "chrome"},
    "microsoft": {"microsoft"},
    "mozilla": {"mozilla"},
    "government": {"government"},
}
GROUPS["professional"] = set().union(*GROUPS.values())


def family(source):
    return next((name for name, starts in FAMILIES if source.startswith(tuple(starts.split()))), source)


def clean(text):
    return str(text).replace("_", "").replace("&", "").strip().rstrip(".…:").strip()


def load(folder):
    """[(project, English, Macedonian)] for the lines that are shown to be older than the cut-off."""
    folder, dates, rows = Path(folder), {}, []
    for d in map(json.loads, (folder / "dates.jsonl").open(encoding="utf-8")):
        dates[(d["source"], d["key"], d["en"], d["mk"]) if "mk" in d else (d["source"], d["key"])] = d["era"]
    for path in sorted(folder.glob("*.jsonl")):
        source = path.stem
        if source in ("dates", "academic") or source.startswith("finki"):  # academic works are counted by hand
            continue
        for d in map(json.loads, path.open(encoding="utf-8")):
            if not d.get("en") or not d.get("mk"):
                continue
            if d.get("origin") == "unknown" and not source.startswith("signal"):
                continue
            keys = (source, d.get("key"), d["en"], d["mk"]), (source, d.get("key")), (source, "*")
            if next((dates[k] for k in keys if k in dates), None) == "before":
                rows.append((family(source), clean(d["en"]), clean(d["mk"])))
    return rows


def count(rows, scope, group, english, macedonian):
    en, mk = (re.compile(x, re.I) for x in (english, macedonian if scope == "label" else rf"(?<!\w)(?:{macedonian})"))
    if scope == "label":
        hits = (p for p, a, b in rows if en.fullmatch(a) and (not macedonian or mk.fullmatch(b)))
    else:
        hits = (p for p, a, b in rows if en.search(a) and mk.search(b))
    return collections.Counter(p for p in hits if group == "all" or p in GROUPS[group])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("english", nargs="?")
    parser.add_argument("macedonian", nargs="?", default="")
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--label", action="store_true")
    parser.add_argument("--from", dest="group", choices=["all", *GROUPS], default="all")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = load(args.corpus)
    if args.check:
        changed = 0
        with (ROOT / "counts.tsv").open(encoding="utf-8", newline="") as file:
            table = list(csv.DictReader(file, delimiter="\t"))
        for r in table:
            found = count(rows, r["scope"], r["from"], r["english"], r["macedonian"])
            if (len(found), sum(found.values())) != (int(r["projects"]), int(r["strings"])):
                changed += 1
                print(
                    f"{r['entry']}: {r['macedonian'] or '(all)'} was {r['projects']}/{r['strings']}, is {len(found)}/{sum(found.values())}"
                )
        print(f"{len(table)} rows, {changed} changed")
        return 1 if changed else 0
    if not args.english:
        parser.error("give an English regex or --check")
    found = count(rows, "label" if args.label else "text", args.group, args.english, args.macedonian)
    print(f"{len(found)} projects, {sum(found.values())} strings")
    if args.show:
        print(", ".join(f"{p} {n}" for p, n in found.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
