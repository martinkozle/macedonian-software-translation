"""The checks of one pair of texts. To add a check, write a function and put it in RULES."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Iterable, Iterator

from mktext.comparison import Comparison, compare
from mktext.findings import Finding, Level
from mktext.glossary import Term
from mktext.icu_rules import check_icu
from mktext.placeholders import placeholders, replace_placeholders, tags
from mktext.wording import check_wording

_ALPHABET = frozenset("абвгдѓежзѕијклљмнњопрстќуфхцчџшѐѝ")
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")
_WORD = re.compile(r"[^\W\d_]+")
_SINGLE_LATIN_VOWEL = re.compile(r"(?<![\w-])[aeo](?![\w-])")
_LATIN_WORD = re.compile(r"(?<![\w-])[a-z]{4,}(?![\w-])")
_IN_BRACKETS_OR_PROTOCOL = re.compile(r"\([^)]*\)|\bhttps?\b")
_WRONG_QUOTES = re.compile(r'"[^"]*[Ѐ-ӿ][^"]*"|”')
_OPENING_MARKS = ' "“„'


def check(english: str, macedonian: str, glossary: Iterable[Term] = ()) -> list[Finding]:
    """What the rules find in one pair of texts, each finding once."""
    comparison = compare(english, macedonian, glossary)
    return list(dict.fromkeys(finding for rule in RULES for finding in rule(comparison)))


# ---------------------------------------------------------------- placeholders and tags


def check_messages(texts: Comparison) -> Iterator[Finding]:
    """The arguments, branches and plural forms of ICU messages."""
    if texts.icu_problem:
        yield Finding(Level.ERROR, f"the ICU message is broken: {texts.icu_problem}")
    if texts.icu_pair:
        yield from check_icu(texts.icu_pair.english, texts.icu_pair.macedonian)


def check_placeholders(texts: Comparison) -> Iterator[Finding]:
    if texts.uses_icu:
        return
    english, macedonian = placeholders(texts.english), placeholders(texts.macedonian)
    for placeholder in sorted(set(english) - set(macedonian)):
        yield Finding(Level.ERROR, f"{english[placeholder]} is missing")
    for placeholder in sorted(set(macedonian) - set(english)):
        message = f"{macedonian[placeholder]} is not in the English"
        if placeholder.is_numbered:
            message += ", or is in another place than there: number them, as in %2$s"
        yield Finding(Level.ERROR, message)


def check_tags(texts: Comparison) -> Iterator[Finding]:
    different = tags(texts.english) ^ tags(texts.macedonian)
    if different:
        yield Finding(Level.ERROR, "the tags differ: " + ", ".join(sorted(f"{tag}>" for tag in different)))


# ---------------------------------------------------------------- letters and words


def check_accents(texts: Comparison) -> Iterator[Finding]:
    if not unicodedata.is_normalized("NFC", texts.plain):
        yield Finding(Level.ERROR, "an accent is a separate character; use ѐ (U+0450) and ѝ (U+045D)")


def check_letters(texts: Comparison) -> Iterator[Finding]:
    """Words that mix two alphabets, and letters that Macedonian does not have."""
    for word in dict.fromkeys(_WORD.findall(texts.prose)):
        latin, cyrillic = _letters_of("LATIN", word), _letters_of("CYRILLIC", word)
        if latin and cyrillic:
            fewer = latin if len(latin) <= len(cyrillic) else cyrillic
            letters = ", ".join(f"{letter} is U+{ord(letter):04X}" for letter in dict.fromkeys(fewer))
            yield Finding(Level.ERROR, f"„{word}“ mixes Latin and Cyrillic: {letters}")
        if word in texts.english:  # the name of a language, such as Русский
            continue
        for letter in cyrillic:
            if letter.lower() not in _ALPHABET:
                yield Finding(Level.ERROR, f"„{letter}“ in „{word}“ is not a Macedonian letter")


def _letters_of(script: str, word: str) -> list[str]:
    return [letter for letter in word if script in unicodedata.name(letter, "")]


def check_single_vowels(texts: Comparison) -> Iterator[Finding]:
    """The words „а“, „е“ and „о“ typed with a Latin letter."""
    if not _CYRILLIC.search(texts.prose):
        return
    english_words = _latin_words(texts.english)
    for vowel in _SINGLE_LATIN_VOWEL.findall(texts.prose):
        if vowel not in english_words:
            yield Finding(Level.ERROR, f'the word "{vowel}" is a Latin letter')


def check_english_words(texts: Comparison) -> Iterator[Finding]:
    """English words in a Macedonian sentence, if they are not in brackets or in the glossary."""
    if not _CYRILLIC.search(texts.prose):
        return
    allowed = {word for term in texts.terms for word in re.findall(r"[a-z]+", term.macedonian)}
    left_over = _latin_words(texts.english) - allowed
    words = _LATIN_WORD.findall(_IN_BRACKETS_OR_PROTOCOL.sub(" ", texts.prose))
    found = [word for word in dict.fromkeys(words) if word in left_over]
    if found:
        yield Finding(Level.WARNING, "English words left: " + ", ".join(found))


def _latin_words(text: str) -> set[str]:
    return {word.lower() for word in re.findall(r"[A-Za-z]+", text)}


def check_spelling(texts: Comparison) -> Iterator[Finding]:
    return check_wording(texts.plain)


def check_untranslated(texts: Comparison) -> Iterator[Finding]:
    if texts.english != texts.macedonian:
        return
    if re.search(r"\b[a-z]{3,}", replace_placeholders(texts.english, "")):
        yield Finding(Level.WARNING, "the text is still English")


# ---------------------------------------------------------------- punctuation, spaces and capitals


def check_quotation_marks(texts: Comparison) -> Iterator[Finding]:
    if _WRONG_QUOTES.search(texts.plain):
        yield Finding(Level.WARNING, "the quotation marks are „ and “")


def check_end_signs(texts: Comparison) -> Iterator[Finding]:
    """A colon, a question mark or an ellipsis at the end of only one of the texts."""
    if not (texts.english_end and texts.macedonian_end):
        return
    for sign in ":?…":
        in_english = texts.english_end == sign
        if in_english != (texts.macedonian_end == sign):
            verb = "ends" if in_english else "does not end"
            yield Finding(Level.WARNING, f'the English {verb} with "{sign}"')


def check_full_stop(texts: Comparison) -> Iterator[Finding]:
    ends = (texts.english_end, texts.macedonian_end)
    if not all(ends) or "!" in ends or len(texts.english) <= 4:
        return
    in_english = texts.english_end == "."
    if in_english != (texts.macedonian_end == "."):
        verb = "ends" if in_english else "does not end"
        yield Finding(Level.WARNING, f"the English {verb} with a full stop")


def check_exclamation_mark(texts: Comparison) -> Iterator[Finding]:
    if texts.macedonian_end == "!" and texts.english_end != "!":
        yield Finding(Level.WARNING, "an exclamation mark that the English does not have")


def check_outer_spaces(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = texts.english, texts.macedonian
    at_start = len(english) - len(english.lstrip()) != len(macedonian) - len(macedonian.lstrip())
    at_end = len(english) - len(english.rstrip()) != len(macedonian) - len(macedonian.rstrip())
    if at_start or at_end:
        yield Finding(Level.ERROR, "the spaces at the start or the end differ")


def check_first_letter(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = texts.english.lstrip(_OPENING_MARKS), texts.macedonian.lstrip(_OPENING_MARKS)
    if english[:1].isupper() and macedonian[:1].islower():
        yield Finding(Level.WARNING, "the English starts with a capital letter")


# ---------------------------------------------------------------- glossary


def check_terms(texts: Comparison) -> Iterator[Finding]:
    """Words that the glossary rejects, unless they are right for another term in the same text."""
    chosen = [term.macedonian for term in texts.terms]
    for term in texts.terms:
        for word in term.rejected_words:
            if len(word) < 3 or any(_contains_word(text, word) for text in chosen):
                continue
            if _contains_word(texts.plain, word):
                rejected = f'„{word}“ for "{term.english}" ({term.part_of_speech})'
                yield Finding(Level.TERM, f"{rejected}: the glossary has „{term.macedonian}“")


def _contains_word(text: str, word: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text, re.IGNORECASE))


Rule = Callable[[Comparison], Iterator[Finding]]

RULES: tuple[Rule, ...] = (
    check_messages,
    check_placeholders,
    check_tags,
    check_accents,
    check_letters,
    check_single_vowels,
    check_english_words,
    check_spelling,
    check_quotation_marks,
    check_end_signs,
    check_full_stop,
    check_exclamation_mark,
    check_outer_spaces,
    check_first_letter,
    check_untranslated,
    check_terms,
)
