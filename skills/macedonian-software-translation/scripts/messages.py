"""Read placeholders, tags, ICU messages and gettext files. Used by terms.py and check.py."""

import contextlib
import io
import re
import sys
from collections.abc import Iterator

TAG = re.compile(r"</?([A-Za-z][\w-]*|\d+)(?:\s[^<>]*)?/?>")
HTML = set(
    "a b i u s em strong br p span div code pre kbd small sub sup ul ol li h1 h2 h3 h4 h5 h6 img hr table tr td th "
    "font tt big mark".split()
)
PRINTF = re.compile(
    r"%(?:(\d+)\$|(\(\w+\)))?[-+0#]*\d*(?:\.\d+)?(?:hh|h|ll|l|z)?([@sd]|[iufFxXcgG](?![A-Za-z]))|%(\{\w+\})"
)
BRACES = re.compile(r"\$?\{\{\s*[^{}]+?\s*\}\}|\$\{[^{}]+\}|\{[\w.\-]*\}")
ARGUMENT = re.compile(r"\s*([\w.\-]*)\s*(?:,\s*(\w+)\s*)?")
OFFSET = re.compile(r"\s*(?:offset:\d+\s*)?")
BRANCH = re.compile(r"(=\d+|[\w\-]+)\s*\{")
ICU = re.compile(r"\{\s*[\w.\-]+\s*,\s*(?:plural|select|selectordinal|number|date|time)\b")


def parse_icu(s):
    """A list of text and (name, type, options) tuples; options is None for a plain argument."""

    def message(i, depth, hash_ok):
        out, text = [], ""
        while i < len(s):
            c = s[i]
            if c == "'" and s[i + 1 : i + 2] == "'":
                text, i = text + "'", i + 2
            elif c == "'" and s[i + 1 : i + 2] in ("{", "}"):
                end = s.find("'", i + 1)
                end = len(s) if end < 0 else end
                text, i = text + s[i + 1 : end], end + 1
            elif c == "}" and depth:
                break
            elif c == "}":
                raise ValueError("a } without a {")
            elif c == "#" and hash_ok:
                out, text, i = [*out, text, ("#", "number", None)], "", i + 1
            elif c == "{":
                node, i = argument(i + 1, depth, hash_ok)
                out, text = [*out, text, node], ""
            else:
                text, i = text + c, i + 1
        else:
            if depth:
                raise ValueError("a { is not closed")
        return [x for x in [*out, text] if x], i

    def argument(i, depth, hash_ok):
        m = ARGUMENT.match(s, i)
        if not m:
            raise ValueError("cannot read an argument")
        name, kind, i = m.group(1), m.group(2), m.end()
        if kind not in ("plural", "select", "selectordinal"):
            end = s.find("}", i)
            if end < 0:
                raise ValueError("a { is not closed")
            return (name, kind or "text", None), end + 1
        i, options = i + (s[i : i + 1] == ","), {}
        while True:
            space = OFFSET.match(s, i)
            i = space.end() if space else i
            if s[i : i + 1] == "}":
                return (name, kind, options), i + 1
            m = BRANCH.match(s, i)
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


def use_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows uses another encoding for pipes
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")


def visible(text: str) -> str:
    """The text without placeholders, tags and ICU syntax."""
    if ICU.search(text):
        with contextlib.suppress(ValueError):
            text = text_of(parse_icu(text))
    return PRINTF.sub(" ", BRACES.sub(" ", TAG.sub(" ", text)))


def placeholders(text: str) -> dict[tuple[str, ...], str]:
    """Placeholders by what they stand for: %s and %1$s are the same if %s is the first one."""
    out: dict[tuple[str, ...], str] = {("{", re.sub(r"\s", "", x)): x for x in BRACES.findall(text)}
    position = 0
    for m in PRINTF.finditer(text.replace("%%", "")):
        number, name, kind, braces = m.groups()
        if not (number or name or braces):
            position += 1
        kind = "d" if kind in ("i", "u") else kind or ""
        out["%", name or braces or number or str(position), kind] = m.group()
    return out


def tags(text: str) -> set[str]:
    """Opening and closing tags. Text such as <unknown> is not a tag."""
    out = set()
    for m in TAG.finditer(text):
        t, name = m.group(), m.group(1)
        if name.lower() in HTML or f"</{name}" in text or t.endswith("/>") or "=" in t:
            out.add(("</" if t.startswith("</") else "<") + name)
    return out


def po_entries(text: str) -> Iterator[dict[str, str]]:
    """The entries of a gettext file as {"msgid": ..., "msgstr[0]": ..., "fuzzy": "yes"}."""
    entry: dict[str, str] = {}
    field = ""
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r'(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s*(".*")$', line)
        if (line.startswith("#") or (m and m.group(1) in ("msgctxt", "msgid"))) and any(
            k.startswith("msgstr") for k in entry
        ):
            yield entry
            entry = {}
        if line.startswith("#,") and "fuzzy" in line:
            entry["fuzzy"] = "yes"
        if m:
            field, line = m.groups()
            entry[field] = ""
        if line.startswith('"') and field in entry:
            entry[field] += re.sub(
                r"\\(.)", lambda x: {"n": "\n", "t": "\t", "r": "\r"}.get(x.group(1), x.group(1)), line[1:-1]
            )
    if any(k.startswith("msgstr") for k in entry):
        yield entry
