"""Spelling and wording that is wrong whatever the English says."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from mktext.findings import Finding, Level, Message


@dataclass(frozen=True)
class WordingRule:
    pattern: re.Pattern[str]
    level: Level
    advice: Message


def _error(pattern: str, english: str, macedonian: str) -> WordingRule:
    return WordingRule(re.compile(pattern, re.IGNORECASE), Level.ERROR, Message(english, macedonian))


def _warning(pattern: str, english: str, macedonian: str) -> WordingRule:
    return WordingRule(re.compile(pattern, re.IGNORECASE), Level.WARNING, Message(english, macedonian))


WORDING_RULES = (
    _error(
        r"\b(?:до|соз|пре|из|про|об)дади(?:те)?\b|\bсоздади(?:те)?\b",
        "the imperative ends in -дај: додај, создај",
        "заповедниот начин завршува на -дај: додај, создај",
    ),
    _error(r"\bпревзе[мд]\w*", "without „в“: преземи, преземање", "се пишува без „в“: преземи, преземање"),
    _error(
        r"\bпо(?:држ|дрш)\w*",
        "with two „д“: поддршка, поддржува",
        "се пишува со две „д“: поддршка, поддржува",
    ),
    _error(
        r"\bнемож(?:е|ам|ат|еш|еме|ете|еше)\b|\bнеуспеа(?:в|вме|вте|ја)?\b",
        "„не“ stands apart from the verb",
        "„не“ се пишува одвоено од глаголот",
    ),
    _error(r"\bсеуште\b", "write „сѐ уште“", "се пишува „сѐ уште“"),
    _warning(
        r"\bсе уште\b(?! по)",
        '"still" and "yet" are „сѐ уште“',
        "„still“ и „yet“ се преведуваат со „сѐ уште“",
    ),
    _error(r"\bво предвид\b", "write „предвид“ without „во“", "се пишува „предвид“, без „во“"),
    _error(r"\bда ли\b", "write „дали“", "се пишува „дали“"),
    _error(
        r"\b(?:све|сутра|вечерас|тачно|уствари|пречиц[аи]|подешавањ[ае]|обавештењ[ае])\b",
        "this is Serbian",
        "ова е српски збор",
    ),
    _warning(
        r"\bбило (?:кој|која|кое|кои|каков|каква|какво|какви|што|каде|кога|кого|чиј)\b",
        "the pronoun comes first: кој било, што било",
        "заменката стои прва: кој било, што било",
    ),
    _warning(r"(?<=[\d}#] )(?:денови|часови)\b", "after a number: дена, часа", "по број: дена, часа"),
    _warning(
        r"\b(?-i:[A-Z]{2,5})-(?:от|та|то|ите)\b",
        "put the article on a noun: PIN-кодот, URL-адресата",
        "членот се додава на именка: PIN-кодот, URL-адресата",
    ),
    _warning(
        r"\b(?-i:PIN|URL|IP|QR|SIM|USB|XML|PDF|HTML|JSON|CSV|API) "
        r"(?:код|адрес|датотек|картичк|уред|документ|клуч)\w*",
        "a hyphen after the abbreviation: PIN-код",
        "по кратенката се пишува цртичка: PIN-код",
    ),
    _warning(r"\b(?:ве )?молиме\b", 'leave out "please"', "„please“ не се преведува"),
    _warning(r"\.\.\.", "use one character: …", "трите точки се еден знак: …"),
    _warning(r"—", "Macedonian uses the short dash: –", "во македонскиот се пишува кратка црта: –"),
    _warning(
        r"(?<=[а-шѓѕјљњќџ])(?:\((?:а|и|та|ти|на|ка)\)|/(?:а|и|та|ла)\b)",
        "do not write two forms; choose a wording without gender or number",
        "не се пишуваат две форми; подобар е текст што не зависи од род и број",
    ),
)


def is_misspelled(word: str) -> bool:
    """Whether a rule reports this word as an error."""
    return any(rule.level is Level.ERROR and rule.pattern.fullmatch(word) for rule in WORDING_RULES)


def check_wording(text: str) -> Iterator[Finding]:
    """The first place in the text where each rule applies."""
    for rule in WORDING_RULES:
        match = rule.pattern.search(text)
        if match:
            found = match.group().strip()
            message = Message(f"„{found}“: {rule.advice.english}", f"„{found}“: {rule.advice.macedonian}")
            yield Finding(rule.level, message, found)
