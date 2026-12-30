"""Rules that look for a pattern in the Macedonian text alone; wording.py and grammar.py have the lists."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass

from mktext.findings import Level, Message, Rule
from mktext.letters import has_clean_words, with_capitals_of

Correction = Callable[["re.Match[str]"], str]
"""Gives the correct form of a match, or "" if it is not certain. Capitals are restored afterwards."""


@dataclass(frozen=True)
class PatternRule:
    pattern: re.Pattern[str]
    rule: Rule
    advice: Message
    correct: Correction


@dataclass(frozen=True)
class Hit:
    """A place where a rule applies."""

    rule: Rule
    advice: Message
    found: str
    suggestion: str


def always(correct: str) -> Correction:
    return lambda _: correct


not_certain = always("")


def error(pattern: str, title: Message, advice: Message, correct: Correction) -> PatternRule:
    return PatternRule(re.compile(pattern, re.IGNORECASE), Rule(Level.ERROR, title), advice, correct)


def warning(pattern: str, title: Message, advice: Message, correct: Correction = not_certain) -> PatternRule:
    return PatternRule(re.compile(pattern, re.IGNORECASE), Rule(Level.WARNING, title), advice, correct)


def any_of(words: Iterable[str]) -> str:
    """A pattern for one of the words. The longest comes first, or it would match only in part."""
    longest_first = sorted(set(words), key=lambda word: (-len(word), word))
    return "(?:" + "|".join(re.escape(word) for word in longest_first) + ")"


def first_hits(rules: Iterable[PatternRule], text: str) -> Iterator[Hit]:
    """The first place in the text where each rule applies."""
    for rule in rules:
        match = rule.pattern.search(text)
        if match:
            suggestion = with_capitals_of(match.group(), rule.correct(match))
            is_clean = has_clean_words(suggestion)
            yield Hit(rule.rule, rule.advice, match.group().strip(), suggestion if is_clean else "")
