#!/usr/bin/env python3
"""Check a Macedonian software translation for mistakes that a script can find.

    python3 scripts/check.py en.json mk.json       # flat or nested JSON, i18next, ARB
    python3 scripts/check.py mk.po                 # gettext
    python3 scripts/check.py pairs.tsv             # English <tab> Macedonian, one pair per line
    python3 scripts/check.py --pair "Add" "Додај"
    --errors   print only the errors

error    breaks the message, or is a spelling mistake
warning  often wrong; read the text and decide. A warning can be a false alarm.
term     a word that the glossary does not choose, one line per word. If the project always uses that word, keep it.

It cannot tell whether a sentence is good Macedonian or has the right meaning. Exit code 1 if there is an error.
"""
import argparse
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import terms as glossary  # noqa: E402

TAG = re.compile(r"</?(?:[A-Za-z][\w-]*|\d+)(?:\s[^<>]*)?/?>")
HTML = set("a b i u s em strong br p span div code pre kbd small sub sup ul ol li h1 h2 h3 h4 h5 h6 img hr table tr td th font tt big mark".split())
PRINTF = re.compile(r"%(?:(\d+)\$|(\(\w+\)))?[-+0#]*\d*(?:\.\d+)?(?:hh|h|ll|l|z)?([@sd]|[iufFxXcgG](?![A-Za-z]))|%(\{\w+\})")
BRACES = re.compile(r"\$?\{\{\s*[^{}]+?\s*\}\}|\$\{[^{}]+\}|\{[\w.\-]*\}")
ICU = re.compile(r"\{\s*[\w.\-]+\s*,\s*(?:plural|select|selectordinal|number|date|time)\b")
CODE = re.compile(r"https?://\S+|&#?\w+;|\S+@\S+\.\S+|`[^`]*`|\S*[/\\_*=]\S*|\b[\w-]+\.[a-z]{2,4}\b")
ALPHABET = set("абвгдѓежзѕијклљмнњопрстќуфхцчџшѐѝ")
PLURAL = {"one", "other"}
ORDINAL = {"one", "two", "many", "other"}

# (pattern, level, message). Spelling and grammar that is wrong whatever the English says.
WRONG = [(re.compile(p, re.I), level, message) for p, level, message in [
    (r"\b(?:до|соз|пре|из|про|об)дади(?:те)?\b|\bсоздади(?:те)?\b", "error", "the imperative ends in -дај: додај, создај"),
    (r"\bпревзе[мд]\w*", "error", "without „в“: преземи, преземање"),
    (r"\bпо(?:држ|дрш)\w*", "error", "with two „д“: поддршка, поддржува"),
    (r"\bнемож(?:е|ам|ат|еш|еме|ете|еше)\b|\bнеуспеа(?:в|вме|вте|ја)?\b", "error", "„не“ stands apart from the verb"),
    (r"\bсеуште\b", "error", "write „сѐ уште“"),
    (r"\bсе уште\b(?! по)", "warning", "\"still\" and \"yet\" are „сѐ уште“"),
    (r"\bво предвид\b", "error", "write „предвид“ without „во“"),
    (r"\bда ли\b", "error", "write „дали“"),
    (r"\b(?:све|сутра|вечерас|тачно|уствари|пречиц[аи]|подешавањ[ае]|обавештењ[ае])\b", "error", "this is Serbian"),
    (r"\bбило (?:кој|која|кое|кои|каков|каква|какво|какви|што|каде|кога|кого|чиј)\b", "warning", "the pronoun comes first: кој било, што било"),
    (r"(?<=[\d}#] )(?:денови|часови)\b", "warning", "after a number: дена, часа"),
    (r"\b(?-i:[A-Z]{2,5})-(?:от|та|то|от|ите)\b", "warning", "put the article on a noun: PIN-кодот, URL-адресата"),
    (r"\b(?-i:PIN|URL|IP|QR|SIM|USB|XML|PDF|HTML|JSON|CSV|API) (?:код|адрес|датотек|картичк|уред|документ|клуч)\w*", "warning", "a hyphen after the abbreviation: PIN-код"),
    (r"\b(?:ве )?молиме\b", "warning", "leave out \"please\""),
    (r"\.\.\.", "warning", "use one character: …"),
    (r"—", "warning", "Macedonian uses the short dash: –"),
    (r"(?<=[а-шѓѕјљњќџ])(?:\((?:а|и|та|ти|на|ка)\)|/(?:а|и|та|ла)\b)", "warning", "do not write two forms; choose a wording without gender or number"),
]]


# ---------------------------------------------------------------- ICU messages

def parse_icu(s):
    """A list of text and (name, type, options) tuples; options is None for a plain argument."""
    def message(i, depth, hash_ok):
        out, text = [], ""
        while i < len(s):
            c = s[i]
            if c == "'" and s[i + 1:i + 2] == "'":
                text, i = text + "'", i + 2
            elif c == "'" and s[i + 1:i + 2] in ("{", "}"):
                end = s.find("'", i + 1)
                end = len(s) if end < 0 else end
                text, i = text + s[i + 1:end], end + 1
            elif c == "}" and depth:
                break
            elif c == "}":
                raise ValueError("a } without a {")
            elif c == "#" and hash_ok:
                out, text, i = out + [text, ("#", "number", None)], "", i + 1
            elif c == "{":
                node, i = argument(i + 1, depth, hash_ok)
                out, text = out + [text, node], ""
            else:
                text, i = text + c, i + 1
        else:
            if depth:
                raise ValueError("a { is not closed")
        return [x for x in out + [text] if x], i

    def argument(i, depth, hash_ok):
        m = re.compile(r"\s*([\w.\-]*)\s*(?:,\s*(\w+)\s*)?").match(s, i)
        name, kind, i = m.group(1), m.group(2), m.end()
        if kind not in ("plural", "select", "selectordinal"):
            end = s.find("}", i)
            if end < 0:
                raise ValueError("a { is not closed")
            return (name, kind or "text", None), end + 1
        i, options = i + (s[i:i + 1] == ","), {}
        while True:
            i = re.compile(r"\s*(?:offset:\d+\s*)?").match(s, i).end()
            if s[i:i + 1] == "}":
                return (name, kind, options), i + 1
            m = re.compile(r"(=\d+|[\w\-]+)\s*\{").match(s, i)
            if not m:
                raise ValueError(f"cannot read the branches of {{{name}, {kind}}}")
            options[m.group(1)], i = message(m.end(), depth + 1, hash_ok or kind != "select")
            i += 1
    return message(0, 0, False)[0]


def walk(ast):
    for node in ast:
        if isinstance(node, tuple):
            yield node
            for branch in (node[2] or {}).values():
                yield from walk(branch)


def text_of(ast):
    out = []
    for node in ast:
        if isinstance(node, str):
            out.append(node)
        elif node[2] is None:
            out.append("{}" if node[0] != "#" else "#")
        else:
            out += [" " + text_of(b) + " " for b in node[2].values()]
    return "".join(out)


def finished(ast):
    """The sentence as shown for a large number."""
    out = ""
    for node in ast:
        if isinstance(node, str):
            out += node
        elif node[2] is None:
            out += "0"
        else:
            out += finished(node[2].get("other", []))
    return out


def shows_number(branch, name):
    return any(n[2] is None and n[0] in ("#", name) for n in walk(branch))


def check_icu(src, tgt, add):
    have, want = ({n[0] for n in walk(t)} - {"#"} for t in (tgt, src))
    for name in sorted(want - have):
        add("error", f"{{{name}}} is missing")
    for name in sorted(have - want):
        add("error", f"{{{name}}} is not in the English")
    selects = {n[0]: set(n[2]) for n in walk(src) if n[1] == "select"}
    for name, kind, options in walk(tgt):
        if options is None:
            continue
        if "other" not in options:
            add("error", f'{{{name}, {kind}}} has no "other" branch')
        if kind == "select":
            for branch in sorted(set(options) - selects.get(name, set(options)) - {"other"}):
                add("error", f'{{{name}, select}} has a branch "{branch}" that the English does not have')
            continue
        allowed = PLURAL if kind == "plural" else ORDINAL
        for branch in options:
            if branch not in allowed and not branch.startswith("="):
                add("error", f'"{branch}" does not exist in Macedonian; use {", ".join(sorted(allowed))} or =N')
        if kind != "plural":
            continue
        if "one" not in options:
            if any(n[1] == "plural" and n[0] == name and "one" in n[2] for n in walk(src)):
                add("warning", f'{{{name}, plural}} has no "one" branch, which 1, 21, 31 and 101 need')
        elif shows_number(options.get("other", []), name) and not shows_number(options["one"], name):
            add("error", f'"one" of {{{name}}} also covers 21, 31 and 101: write # there, and put a text without a number in =1')


# ---------------------------------------------------------------- one text

def use_utf8():
    for stream in (sys.stdout, sys.stderr):  # Windows uses another encoding for pipes
        stream.reconfigure(encoding="utf-8")


def visible(text):
    """The text without placeholders, tags and ICU syntax."""
    if ICU.search(text):
        try:
            text = text_of(parse_icu(text))
        except ValueError:
            pass
    return PRINTF.sub(" ", BRACES.sub(" ", TAG.sub(" ", text)))


def placeholders(text):
    """Placeholders by what they stand for: %s and %1$s are the same if %s is the first one."""
    out = {("{", re.sub(r"\s", "", x)): x for x in BRACES.findall(text)}
    position = 0
    for m in PRINTF.finditer(text.replace("%%", "")):
        number, name, kind, braces = m.groups()
        if not (number or name or braces):
            position += 1
        out["%", name or braces or number or str(position), {"i": "d", "u": "d"}.get(kind, kind or "")] = m.group()
    return out


def tags(text):
    """Opening and closing tags. Text such as <unknown> is not a tag."""
    out = set()
    for t in TAG.findall(text):
        name = re.match(r"</?([\w-]+)", t).group(1)
        if name.lower() in HTML or f"</{name}" in text or t.endswith("/>") or "=" in t:
            out.add(("</" if t.startswith("</") else "<") + name)
    return out


def last(text):
    text = TAG.sub("", text).rstrip(" \n\"”“'’)")
    return "…" if text.endswith("...") else text[-1:]


def check_letters(en, mk, own, add):
    if unicodedata.normalize("NFC", mk) != mk:
        add("error", "an accent is a separate character; use ѐ (U+0450) and ѝ (U+045D)")
        mk = unicodedata.normalize("NFC", mk)
    clean = CODE.sub(" ", mk)
    english = {w.lower() for w in re.findall(r"[A-Za-z]+", en)}
    cyrillic = re.search(r"[Ѐ-ӿ]", clean)
    for word in dict.fromkeys(re.findall(r"[^\W\d_]+", clean)):
        latin = [c for c in word if "LATIN" in unicodedata.name(c, "")]
        other = [c for c in word if "CYRILLIC" in unicodedata.name(c, "")]
        if latin and other:
            few = latin if len(latin) <= len(other) else other
            add("error", f"„{word}“ mixes Latin and Cyrillic: " + ", ".join(f"{c} is U+{ord(c):04X}" for c in dict.fromkeys(few)))
        for c in dict.fromkeys(other if word not in en else ""):  # names of languages stay
            if c.lower() not in ALPHABET:
                add("error", f"„{c}“ in „{word}“ is not a Macedonian letter")
    for word in dict.fromkeys(re.findall(r"(?<![\w-])[aeo](?![\w-])", clean)) if cyrillic else ():
        if word not in english:
            add("error", f'the word "{word}" is a Latin letter')
    if cyrillic:
        outside = re.sub(r"\([^)]*\)|\bhttps?\b", " ", clean)
        left = [w for w in dict.fromkeys(re.findall(r"(?<![\w-])[a-z]{4,}(?![\w-])", outside)) if w in english - own]
        if left:
            add("warning", "English words left: " + ", ".join(left))


def check_terms(matched, mk, add):
    wanted = [r["mk"].lower() for r in matched]
    for r in matched:
        for form in (f.strip() for f in (r["never"] or "").split(";")):
            if len(form) < 3 or any(re.search(r"(?<!\w)" + re.escape(form.lower()) + r"(?!\w)", w) for w in wanted):
                continue  # right for another meaning of a word in this text
            if re.search(r"(?<!\w)" + re.escape(form) + r"(?!\w)", mk, re.I):
                add("term", f"„{form}“ for \"{r['en']}\" ({r['pos']}): the glossary has „{r['mk']}“")


def check(en, mk, rows=()):
    """A list of (level, message) for one pair of texts."""
    found = []

    def add(level, message):
        if (level, message) not in found:
            found.append((level, message))

    mk_text, en_end, mk_end = mk, en, mk
    if ICU.search(en) or ICU.search(mk):
        try:
            src, tgt = parse_icu(en), None
        except ValueError:
            src = None
        if src is not None:
            try:
                tgt = parse_icu(mk)
            except ValueError as e:
                add("error", f"the ICU message is broken: {e}")
            else:
                check_icu(src, tgt, add)
                mk_text, en_end, mk_end = text_of(tgt), finished(src), finished(tgt)
    else:
        a, b = placeholders(en), placeholders(mk)
        for x in sorted(set(a) - set(b)):
            add("error", f"{a[x]} is missing")
        for x in sorted(set(b) - set(a)):
            add("error", f"{b[x]} is not in the English" + (", or is in another place than there: number them, as in %2$s" if x[0] == "%" and x[1].isdigit() else ""))
    a, b = tags(en), tags(mk)
    if a != b:
        add("error", "the tags differ: " + ", ".join(sorted(t + ">" for t in a ^ b)))

    matched = glossary.find(rows, visible(en))
    plain = BRACES.sub("{}", PRINTF.sub("{}", TAG.sub(" ", mk_text)))
    own = {w for r in matched for w in re.findall(r"[a-z]+", r["mk"])}  # Latin words that the glossary itself uses
    check_letters(en, plain, own, add)
    for rx, level, message in WRONG:
        m = rx.search(plain)
        if m and not (message.startswith("use one") and "..." not in plain):
            add(level, f"„{m.group().strip()}“: {message}")
    if re.search(r'"[^"]*[Ѐ-ӿ][^"]*"|”', plain):
        add("warning", "the quotation marks are „ and “")

    x, y = last(en_end), last(mk_end)
    for sign in ":?…":
        if x and y and (x == sign) != (y == sign):
            add("warning", f'the English {"ends" if x == sign else "does not end"} with "{sign}"')
    if x and y and (x == ".") != (y == ".") and "!" not in (x, y) and len(en) > 4:
        add("warning", f'the English {"ends" if x == "." else "does not end"} with a full stop')
    if y == "!" and x != "!":
        add("warning", "an exclamation mark that the English does not have")
    if (len(en) - len(en.lstrip()), len(en) - len(en.rstrip())) != (len(mk) - len(mk.lstrip()), len(mk) - len(mk.rstrip())):
        add("error", "the spaces at the start or the end differ")
    a, b = en.lstrip(' "“„'), mk.lstrip(' "“„')
    if a[:1].isupper() and b[:1].islower():
        add("warning", "the English starts with a capital letter")
    if en == mk and re.search(r"\b[a-z]{3,}", BRACES.sub("", TAG.sub("", en))):
        add("warning", "the text is still English")
    check_terms(matched, plain, add)
    return found


# ---------------------------------------------------------------- files

def flat(value, prefix=""):
    items = value.items() if isinstance(value, dict) else enumerate(value)
    for k, v in items:
        if str(k).startswith("@"):  # ARB metadata
            continue
        if isinstance(v, (dict, list)):
            yield from flat(v, f"{prefix}{k}.")
        elif isinstance(v, str):
            yield f"{prefix}{k}", v


def counted(one, other):
    """The English to compare the form for one with. It also covers 21, 31 and 101, so it needs the number."""
    return other if set(placeholders(one)) < set(placeholders(other)) else one


def read_json(en_file, mk_file):
    en, mk = (dict(flat(json.loads(Path(f).read_text(encoding="utf-8-sig")))) for f in (en_file, mk_file))
    pairs, notes = [], []
    for key, text in mk.items():
        if not text:
            continue
        m = re.fullmatch(r"(.*[_.])(zero|one|two|few|many|other)", key, re.S)  # i18next, Rails
        other = en.get(m.group(1) + "other") if m else None
        if other is None and key in en:
            pairs.append((key, en[key], text))
        elif other is None:
            notes.append((key, "error", "this key is not in the English file"))
        elif m.group(2) not in (ORDINAL if m.group(1).endswith("ordinal_") else PLURAL | {"zero"}):
            notes.append((key, "error", "Macedonian has only the forms one and other"))
        elif m.group(2) != "zero":
            pairs.append((key, counted(en.get(key, other), other), text))
    return pairs, notes, sum(1 for k in en if not mk.get(k))


def po_entries(text):
    """The entries of a gettext file as {"msgid": ..., "msgstr[0]": ..., "fuzzy": True}."""
    entry, field = {}, None
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r'(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s*(".*")$', line)
        if (line.startswith("#") or m and m.group(1) in ("msgctxt", "msgid")) and any(k.startswith("msgstr") for k in entry):
            yield entry
            entry = {}
        if line.startswith("#,") and "fuzzy" in line:
            entry["fuzzy"] = True
        if m:
            field, line = m.groups()
            entry[field] = ""
        if line.startswith('"') and field in entry:
            entry[field] += re.sub(r"\\(.)", lambda x: {"n": "\n", "t": "\t", "r": "\r"}.get(x.group(1), x.group(1)), line[1:-1])
    if any(k.startswith("msgstr") for k in entry):
        yield entry


def read_po(text):
    """Pairs of a gettext file, notes on its header, and the number of texts without a translation."""
    pairs, notes, missing = [], [], 0
    for e in po_entries(text):
        en, many = e.get("msgid", ""), e.get("msgid_plural")
        if not en:
            m = re.search(r"Plural-Forms:([^\n]*)", e.get("msgstr", ""))
            rule = re.sub(r"\s", "", m.group(1)) if m else ""
            if m and not ("nplurals=2" in rule and "%100" in rule):
                notes.append(("header", "warning", "Plural-Forms should be: nplurals=2; plural=(n%10==1 && n%100!=11) ? 0 : 1;"))
        elif e.get("fuzzy"):  # gettext does not show these
            missing += 1
        elif many is None:
            pairs.append((en, en, e.get("msgstr", "")))
        else:
            pairs += [(en + " [0]", counted(en, many), e.get("msgstr[0]", "")), (en + " [1]", many, e.get("msgstr[1]", ""))]
    return pairs, notes, missing + sum(1 for p in pairs if not p[2])


def read(files):
    kinds = [Path(f).suffix.lower() for f in files]
    if len(files) == 2 and set(kinds) <= {".json", ".arb"}:
        return read_json(*files)
    if kinds == [".po"]:
        return read_po(Path(files[0]).read_text(encoding="utf-8-sig"))
    if kinds == [".tsv"]:
        lines = [x.split("\t") for x in Path(files[0]).read_text(encoding="utf-8-sig").splitlines() if x.strip()]
        for n, x in enumerate(lines, 1):
            if len(x) < 2:
                raise ValueError(f"no tab in line {n}")
        return [(x[0], x[0], x[1]) for x in lines], [], sum(1 for x in lines if not x[1])
    raise ValueError("give two JSON files (English first), one .po file or one .tsv file")


def main():
    use_utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*")
    p.add_argument("--pair", nargs=2, action="append", default=[], metavar=("EN", "MK"))
    p.add_argument("--errors", action="store_true", help="print only the errors")
    o = p.parse_args()
    if not (o.files or o.pair):
        p.error("give two JSON files, one .po file, one .tsv file or --pair")
    pairs, notes, missing = [], [], 0
    if o.files:
        try:
            pairs, notes, missing = read(o.files)
        except (OSError, ValueError) as e:
            sys.exit(f"cannot read the files: {e}")
    pairs += [(en, en, mk) for en, mk in o.pair]
    rows = glossary.load()
    results = notes + [(key, *f) for key, en, mk in pairs if mk for f in check(en, mk, rows)]
    count = collections.Counter(level for _, level, _ in results)
    words = collections.defaultdict(list)
    for key, level, message in results:
        name = " ".join(key.split())[:80]
        if level == "term":
            words[message].append(name)
        elif level == "error" or not o.errors:
            print(f"{level}: {name}: {message}")
    if not o.errors:
        for message, keys in sorted(words.items(), key=lambda x: -len(x[1])):
            print(f"term: {message}; {len(keys)} text{'s' * (len(keys) > 1)}: " + ", ".join(keys[:3]) + (" …" if len(keys) > 3 else ""))
    print(f"{sum(1 for x in pairs if x[2])} texts checked, {count['error']} errors, {count['warning']} warnings, {len(words)} words to look at"
          + (f", {missing} without a translation" if missing else ""), file=sys.stderr)
    return 1 if count["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
