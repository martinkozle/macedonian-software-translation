"""Find placeholders (%s, %name%, {name}, {{name}}, ${name}) and tags (<b>, <0>) in a text."""

from __future__ import annotations

import contextlib
import re
from dataclasses import dataclass

from mktext import icu

_BRACES = re.compile(
    r"\$?\{\{\s*[^{}]+?\s*\}\}|\$\{[^{}]+\}"
    r"|(?:(?<!%)|(?!\{\w+\}))\{[\w.\-]*\}"  # %{name} belongs to _PRINTF
)
TAG = re.compile(r"</?(?P<name>[A-Za-z][\w:-]*|\d+)(?:\s[^<>]*)?/?>")
_PRINTF = re.compile(
    r"%(?P<symfony>[A-Za-z_][\w.]+)%(?!\w)"  # %count%, but not %sdocumentation%s
    r"|%(?:\d+\$)?(?P<apple>#@\w+@)"  # stands for the plural forms in a .stringsdict
    r"|%(?:(?P<number>\d+)\$|(?P<name>\(\w+\)))?"
    r"[-+0#]*\d*(?:\.\d+)?(?:hh|h|ll|l|z)?(?P<type>[@sd]|[iufFxXcgG](?![A-Za-z]))"
    r"|%(?P<braces>\{\w+\})"
)
_HTML_TAGS = frozenset(
    "a b i u s em strong br p span div code pre kbd small sub sup ul ol li h1 h2 h3 h4 h5 h6 img hr table tr "
    "td th font tt big mark".split()
)


@dataclass(frozen=True, order=True)
class Placeholder:
    """What a placeholder stands for: %s and %1$s are equal if %s is the first one."""

    style: str
    name: str
    type: str = ""

    @property
    def is_numbered(self) -> bool:
        """Whether it is found by its place among the other placeholders."""
        return self.style == "%" and self.name.isdigit()


def placeholders(text: str) -> dict[Placeholder, str]:
    """The placeholders of the text and how each is written."""
    found: dict[Placeholder, str] = {}
    for match in _BRACES.finditer(text):
        found[Placeholder("{", re.sub(r"\s", "", match.group()))] = match.group()
    unnumbered = 0
    for match in _PRINTF.finditer(text.replace("%%", "")):
        name = match["symfony"] or match["apple"] or match["name"] or match["braces"] or match["number"]
        if not name:
            unnumbered += 1
            name = str(unnumbered)
        value_type = "d" if match["type"] in ("i", "u") else match["type"] or ""
        found[Placeholder("%", name, value_type)] = match.group()
    return found


def tags(text: str) -> dict[str, str]:
    """Opening and closing tags, such as "<b" and "</b", and how each is written.

    Text such as <unknown> is not a tag.
    """
    found: dict[str, str] = {}
    for match in TAG.finditer(text):
        tag, name = match.group(), match["name"]
        if name.lower() in _HTML_TAGS or f"</{name}" in text or tag.endswith("/>") or "=" in tag:
            found.setdefault(("</" if tag.startswith("</") else "<") + name, tag)
    return found


def replace_placeholders(text: str, replacement: str) -> str:
    """The text with a space for each tag and the replacement for each placeholder."""
    return _PRINTF.sub(replacement, _BRACES.sub(replacement, TAG.sub(" ", text)))


def visible(text: str) -> str:
    """The text without placeholders, tags and ICU syntax."""
    if icu.is_icu(text):
        with contextlib.suppress(ValueError):
            text = icu.all_text(icu.parse(text))
    return replace_placeholders(text, " ")
