"""Spelling and wording that is wrong whatever the English says."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from mktext.findings import Finding, Level


@dataclass(frozen=True)
class WordingRule:
    pattern: re.Pattern[str]
    level: Level
    advice: str


def _error(pattern: str, advice: str) -> WordingRule:
    return WordingRule(re.compile(pattern, re.IGNORECASE), Level.ERROR, advice)


def _warning(pattern: str, advice: str) -> WordingRule:
    return WordingRule(re.compile(pattern, re.IGNORECASE), Level.WARNING, advice)


WORDING_RULES = (
    _error(
        r"\b(?:до|соз|пре|из|про|об)дади(?:те)?\b|\bсоздади(?:те)?\b",
        "the imperative ends in -дај: додај, создај",
    ),
    _error(r"\bпревзе[мд]\w*", "without „в“: преземи, преземање"),
    _error(r"\bпо(?:држ|дрш)\w*", "with two „д“: поддршка, поддржува"),
    _error(
        r"\bнемож(?:е|ам|ат|еш|еме|ете|еше)\b|\bнеуспеа(?:в|вме|вте|ја)?\b",
        "„не“ stands apart from the verb",
    ),
    _error(r"\bсеуште\b", "write „сѐ уште“"),
    _warning(r"\bсе уште\b(?! по)", '"still" and "yet" are „сѐ уште“'),
    _error(r"\bво предвид\b", "write „предвид“ without „во“"),
    _error(r"\bда ли\b", "write „дали“"),
    _error(
        r"\b(?:све|сутра|вечерас|тачно|уствари|пречиц[аи]|подешавањ[ае]|обавештењ[ае])\b",
        "this is Serbian",
    ),
    _warning(
        r"\bбило (?:кој|која|кое|кои|каков|каква|какво|какви|што|каде|кога|кого|чиј)\b",
        "the pronoun comes first: кој било, што било",
    ),
    _warning(r"(?<=[\d}#] )(?:денови|часови)\b", "after a number: дена, часа"),
    _warning(r"\b(?-i:[A-Z]{2,5})-(?:от|та|то|ите)\b", "put the article on a noun: PIN-кодот, URL-адресата"),
    _warning(
        r"\b(?-i:PIN|URL|IP|QR|SIM|USB|XML|PDF|HTML|JSON|CSV|API) "
        r"(?:код|адрес|датотек|картичк|уред|документ|клуч)\w*",
        "a hyphen after the abbreviation: PIN-код",
    ),
    _warning(r"\b(?:ве )?молиме\b", 'leave out "please"'),
    _warning(r"\.\.\.", "use one character: …"),
    _warning(r"—", "Macedonian uses the short dash: –"),
    _warning(
        r"(?<=[а-шѓѕјљњќџ])(?:\((?:а|и|та|ти|на|ка)\)|/(?:а|и|та|ла)\b)",
        "do not write two forms; choose a wording without gender or number",
    ),
)


def check_wording(text: str) -> Iterator[Finding]:
    """The first place in the text where each rule applies."""
    for rule in WORDING_RULES:
        match = rule.pattern.search(text)
        if match:
            yield Finding(rule.level, f"„{match.group().strip()}“: {rule.advice}")
