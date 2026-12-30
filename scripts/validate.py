# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "jsonschema>=4.18"]
# ///
"""Check the glossary. Usage: uv run scripts/validate.py [--strict] [--corpus DIR] [terms/FILE.yaml ...]

Prints the problems of each file and exits with 1 if there is an error.
--strict   warnings fail too
--corpus   also check that every precedent exists in DIR/<source>.jsonl
Naming files limits the report, not the checks: duplicates are still found across all of terms/.
"""

import argparse
import collections
import difflib
import json
import re
import sys
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent
ORIGINS = {"professional", "community", "unknown"}
KINDS = "norm linguist official school books academic software local media web forums translation".split()
ERAS = {"before", "after", "mixed", "unknown"}
GRADES = {"A", "B", "C", "D"}  # see "Grades" in METHOD.md
CUTOFF = "2022-11-30"  # later translations may be AI output and are no independent evidence


class Loader(yaml.SafeLoader):
    """YAML 1.2 scalars: only true and false are booleans, dates stay strings. Duplicate keys are errors."""


Loader.yaml_implicit_resolvers = {
    first: [(tag, rx) for tag, rx in pairs if not tag.endswith((":bool", ":timestamp"))]
    for first, pairs in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
Loader.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$"), list("tf"))


def _mapping(loader, node, deep=False):
    seen = set()
    for key, _ in node.value:
        if key.value in seen:
            raise yaml.constructor.ConstructorError(None, None, f"duplicate key '{key.value}'", key.start_mark)
        seen.add(key.value)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=True)


Loader.add_constructor("tag:yaml.org,2002:map", _mapping)


def load_yaml(path):
    return yaml.load(Path(path).read_text(encoding="utf-8"), Loader)


def key(text):
    return " ".join(str(text).lower().split())


def variants(term):
    """'a/b' and 'a / b' are written for pairs such as вклучи/исклучи; compare the whole and the parts."""
    whole = key(term)
    return {whole, *(p.strip() for p in whole.split("/") if p.strip())}


def has_word(term, text):
    return re.search(rf"(?<![\w-]){re.escape(key(term))}(?![\w-])", key(text)) is not None


def script_problems(text):
    for word in re.findall(r"[^\W\d_]+", text):
        cyrillic = [c for c in word if "\u0400" <= c <= "\u04ff"]
        latin = [c for c in word if c.isalpha() and not "\u0400" <= c <= "\u04ff"]
        if cyrillic and latin:
            yield f"'{word}' mixes Cyrillic with the Latin letter(s) {' '.join(sorted(set(latin)))}"


class Report:
    def __init__(self):
        self.items = collections.defaultdict(list)

    def error(self, file, where, text):
        self.items[file].append(("error", where, text))

    def warn(self, file, where, text):
        self.items[file].append(("warning", where, text))

    def count(self, level, file=None):
        files = [file] if file else list(self.items)
        return sum(1 for f in files for item in self.items.get(f, []) if item[0] == level)


def check_sources(path, report):
    try:
        sources = load_yaml(path)
    except (OSError, yaml.YAMLError) as exc:
        report.error(path.name, "-", " ".join(str(exc).split()))
        return {}
    if not isinstance(sources, dict):
        report.error(path.name, "-", "expected a mapping of source ids")
        return {}
    for sid, src in sources.items():
        src = src if isinstance(src, dict) else {}
        for field in ("title", "publisher", "url", "licence", "origin"):
            if not src.get(field):
                report.error(path.name, sid, f"'{field}' is missing")
        if src.get("origin") and src["origin"] not in ORIGINS:
            report.error(path.name, sid, f"origin '{src['origin']}' is not one of {', '.join(sorted(ORIGINS))}")
        if src.get("era") and src["era"] not in ERAS:
            report.error(path.name, sid, f"era '{src['era']}' is not one of {', '.join(sorted(ERAS))}")
        if src.get("grade") and src["grade"] not in GRADES:
            report.error(path.name, sid, f"grade '{src['grade']}' is not one of {', '.join(sorted(GRADES))}")
        if src.get("url") and not re.match(r"https?://\S+$", str(src["url"])):
            report.error(path.name, sid, "url is not a web address")
    return sources


def load_terms(report, root=ROOT):
    """Return {file name: [entries]} with only the entries that have the right shape."""
    schema = json.loads((root / "schema.json").read_text(encoding="utf-8"))
    checker = jsonschema.Draft202012Validator({**schema, **{"type": "object", "$ref": "#/$defs/entry"}, "items": True})
    files = {}
    for path in sorted((root / "terms").glob("*.yaml")):
        files[path.name] = []
        try:
            data = load_yaml(path)
        except (OSError, yaml.YAMLError) as exc:
            report.error(path.name, "-", "does not parse: " + " ".join(str(exc).split()))
            continue
        if not isinstance(data, list) or not data:
            report.error(path.name, "-", "expected a list of entries")
            continue
        for number, entry in enumerate(data, 1):
            where = entry.get("id", f"entry {number}") if isinstance(entry, dict) else f"entry {number}"
            problems = sorted(checker.iter_errors(entry), key=lambda e: list(map(str, e.absolute_path)))
            for problem in problems:
                place = ".".join(map(str, problem.absolute_path))
                message = problem.message if len(problem.message) < 200 else problem.message[-160:]
                if place == "decided" and problem.validator == "type":
                    message = "status 'reviewed' needs by and on; every other status needs null"
                report.error(path.name, where, f"{place + ': ' if place else ''}{message}")
            if not problems:
                files[path.name].append(entry)
    return files


def check_entry(file, e, sources, report):
    eid = e["id"]
    if e.get("keep_english") and key(e["mk"]) != key(e["en"]):
        report.warn(file, eid, "keep_english is true but mk differs from en")
    if not e["precedents"] and e["confidence"] == "high":
        report.warn(file, eid, "high confidence without a precedent")
    for p in e["precedents"]:
        if p["source"] not in sources:
            near = difflib.get_close_matches(p["source"], sources, 1)
            report.error(
                file, eid, f"unknown source '{p['source']}'" + (f", did you mean '{near[0]}'?" if near else "")
            )
        if p.get("date"):
            if p.get("era") not in ("before", "after"):
                report.error(file, eid, f"precedent {p['source']} {p['id']}: a date needs the era before or after")
            elif (p["date"] > CUTOFF[: len(p["date"])]) != (p["era"] == "after"):
                report.error(
                    file, eid, f"precedent {p['source']} {p['id']}: date {p['date']} does not fit the era {p['era']}"
                )
    kinds = [x["kind"] for x in (e.get("evidence") or {}).get("by_kind", [])]
    if len(kinds) != len(set(kinds)):
        report.error(file, eid, "evidence: a kind of source occurs twice; put its finding in one place")
    if kinds != sorted(kinds, key=KINDS.index):
        report.warn(file, eid, "evidence: the kinds are not in the order of schema.json")
    for x in (e.get("evidence") or {}).get("by_kind", []):
        for sid in x.get("sources") or []:
            if sid not in sources:
                report.error(file, eid, f"evidence: unknown source '{sid}'")
        if x["kind"] != "software" and not x.get("sources"):
            report.warn(file, eid, f"evidence: '{x['kind']}' names no source")
    for r in e.get("rejected") or []:
        if key(r["term"]) == key(e["mk"]):
            report.error(file, eid, f"'{r['term']}' is both preferred and rejected")
    ours = [("mk", e["mk"])]
    ours += [(f"forms.{k}", v) for k, v in (e.get("forms") or {}).items() if isinstance(v, str)]
    ours += [(f"examples[{i}]", x["mk"]) for i, x in enumerate(e.get("examples") or [])]
    wrong = [r["term"] for r in e.get("rejected") or [] if r["level"] == "error"]
    for place, text in ours:
        for problem in script_problems(text):
            report.error(file, eid, f"{place}: {problem}")
        if place.startswith("examples"):
            for term in wrong:
                if has_word(term, text):
                    report.error(file, eid, f"{place}: uses '{term}', which this entry marks as an error")
            if '"' in text or "”" in text:
                report.warn(file, eid, f"{place}: use the quotation marks „ and “")
            if "..." in text:
                report.warn(file, eid, f"{place}: use the single character …")


def check_across(files, report):
    first = {}
    preferred = collections.defaultdict(list)
    for file, entries in files.items():
        for e in entries:
            if e["id"] in first:
                report.error(file, e["id"], f"duplicate id, first used in {first[e['id']]}")
            else:
                first[e["id"]] = file
            for term in variants(e["mk"]):
                preferred[key(e["en"]), term].append((file, e["id"], e["pos"]))
    for file, entries in files.items():
        for e in entries:
            for r in e.get("rejected") or []:
                others = {o for t in variants(r["term"]) for o in preferred.get((key(e["en"]), t), [])} - {
                    (file, e["id"], e["pos"])
                }
                for other_file, other_id, pos in sorted(others):
                    if r["level"] == "avoid" and pos != e["pos"]:
                        continue  # "use the verb, not the noun" is no contradiction
                    text = f"'{r['term']}' is marked '{r['level']}' here but preferred for '{e['en']}' in {other_file}:{other_id}"
                    (report.error if r["level"] == "error" else report.warn)(file, e["id"], text)
            for ref in e.get("see") or []:
                if ref not in first:
                    near = difflib.get_close_matches(ref, first, 1)
                    report.warn(
                        file, e["id"], f"see: no entry '{ref}'" + (f", did you mean '{near[0]}'?" if near else "")
                    )
                elif ref == e["id"]:
                    report.warn(file, e["id"], "see: points to itself")


def corpus_files(sid, sources, folder):
    """A source is one file in the corpus, unless its 'corpus' field names others."""
    stems = (sources.get(sid) or {}).get("corpus") or sid
    stems = [stems] if isinstance(stems, str) else stems
    return [path for path in (Path(folder) / f"{stem}.jsonl" for stem in stems) if path.exists()]


def check_corpus(files, sources, folder, report):
    index = {}
    for file, entries in files.items():
        for e in entries:
            for p in e["precedents"]:
                paths = corpus_files(p["source"], sources, folder)
                if not paths:
                    continue  # norms and dictionaries are not in the corpus
                if p["source"] not in index:
                    rows = (json.loads(line) for path in paths for line in path.open(encoding="utf-8"))
                    index[p["source"]] = set()
                    for r in rows:
                        # Glossary sources have the key "term" everywhere; there the English word identifies the row.
                        index[p["source"]] |= {(str(r["key"]), key(r["mk"])), (key(r["en"]), key(r["mk"]))}
                if not {(p["id"], key(p["mk"])), (key(p["id"]), key(p["mk"]))} & index[p["source"]]:
                    report.warn(file, e["id"], f"precedent not in the corpus: {p['source']} {p['id']} = {p['mk']}")


def run(corpus=None):
    report = Report()
    sources = check_sources(ROOT / "sources.yaml", report)
    files = load_terms(report)
    if not files:
        report.error("terms/", "-", "no term files found")
    for file, entries in files.items():
        for e in entries:
            check_entry(file, e, sources, report)
    check_across(files, report)
    if corpus:
        check_corpus(files, sources, corpus, report)
    return files, sources, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--corpus")
    args = parser.parse_args()
    files, sources, report = run(args.corpus)
    names = [Path(f).name for f in args.files] or ["sources.yaml", *files, *(f for f in report.items if f not in files)]
    for name in dict.fromkeys(names):
        if name not in files and name not in report.items and name != "sources.yaml":
            report.error(name, "-", "no such file in terms/")
        size = f"{len(sources)} sources" if name == "sources.yaml" else f"{len(files.get(name, []))} valid entries"
        print(f"{name}: {size}, {report.count('error', name)} errors, {report.count('warning', name)} warnings")
        for level, where, text in report.items.get(name, []):
            print(f"  {level:<7} {where}: {text}")
    failed = any(report.count("error", n) or (args.strict and report.count("warning", n)) for n in names)
    print("FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
