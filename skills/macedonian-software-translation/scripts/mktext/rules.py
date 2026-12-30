"""The checks of one pair of texts. To add a check, write a function and put it in RULES."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Iterable, Iterator
from dataclasses import replace

from mktext.comparison import Comparison, compare
from mktext.findings import Finding, Level, Message, error, warning
from mktext.glossary import Term
from mktext.icu_rules import check_icu
from mktext.placeholders import placeholders, replace_placeholders, tags
from mktext.wording import check_wording, is_misspelled

_ALPHABET = frozenset("абвгдѓежзѕијклљмнњопрстќуфхцчџшѐѝ")
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")
_WORD = re.compile(r"[^\W\d_]+")
_WORD_WITH_LOOSE_ACCENT = re.compile(r"\w+[\u0300-\u036f][\w\u0300-\u036f]*")
_SINGLE_LATIN_VOWEL = re.compile(r"(?<![\w-])[aeo](?![\w-])")
_LATIN_WORD = re.compile(r"(?<![\w-])[a-z]{4,}(?![\w-])")
_IN_BRACKETS_OR_PROTOCOL = re.compile(r"\([^)]*\)|\bhttps?\b")
_WRONG_QUOTES = re.compile(r'"[^"]*[Ѐ-ӿ][^"]*"|”')
_OPENING_MARKS = ' "“„'
_PARTS_OF_SPEECH = {
    "abbreviation": "кратенка",
    "adjective": "придавка",
    "adverb": "прилог",
    "conjunction": "сврзник",
    "interjection": "извик",
    "noun": "именка",
    "phrase": "израз",
    "preposition": "предлог",
    "pronoun": "заменка",
    "proper noun": "сопствена именка",
    "verb": "глагол",
}


def check(english: str, macedonian: str, glossary: Iterable[Term] = ()) -> list[Finding]:
    """What the rules find in one pair of texts, each finding once."""
    comparison = compare(english, macedonian, glossary)
    findings = (_with_exact_fragment(finding, macedonian) for rule in RULES for finding in rule(comparison))
    return list(dict.fromkeys(findings))


def _with_exact_fragment(finding: Finding, macedonian: str) -> Finding:
    """Without the fragment if it is not in the text, because a tag or a placeholder was inside it."""
    return finding if finding.fragment in macedonian else replace(finding, fragment="")


# ---------------------------------------------------------------- placeholders and tags


def check_messages(texts: Comparison) -> Iterator[Finding]:
    """The arguments, branches and plural forms of ICU messages."""
    if texts.icu_problem:
        yield error(
            f"the ICU message is broken: {texts.icu_problem.english}",
            f"ICU-пораката е неисправна: {texts.icu_problem.macedonian}",
        )
    if texts.icu_pair:
        yield from check_icu(texts.icu_pair.english, texts.icu_pair.macedonian)


def check_placeholders(texts: Comparison) -> Iterator[Finding]:
    if texts.uses_icu:
        return
    english, macedonian = placeholders(texts.english), placeholders(texts.macedonian)
    for placeholder in sorted(set(english) - set(macedonian)):
        yield error(f"{english[placeholder]} is missing", f"Недостасува {english[placeholder]}")
    for placeholder in sorted(set(macedonian) - set(english)):
        written = macedonian[placeholder]
        if placeholder.is_numbered:
            yield error(
                f"{written} is not in the English, or is in another place than there: "
                "number them, as in %2$s",
                f"Во англискиот текст нема {written} или е на друго место; потребни се броеви, како во %2$s",
                written,
            )
        else:
            yield error(f"{written} is not in the English", f"Во англискиот текст нема {written}", written)


def check_tags(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = tags(texts.english), tags(texts.macedonian)
    different = ", ".join(sorted(f"{tag}>" for tag in english.keys() ^ macedonian.keys()))
    if different:
        extra = [written for tag, written in macedonian.items() if tag not in english]
        yield error(
            f"the tags differ: {different}",
            f"Ознаките се разликуваат: {different}",
            extra[0] if extra else "",
        )


# ---------------------------------------------------------------- letters and words


def check_accents(texts: Comparison) -> Iterator[Finding]:
    if not unicodedata.is_normalized("NFC", texts.plain):
        words = _WORD_WITH_LOOSE_ACCENT.findall(texts.macedonian)
        yield error(
            "an accent is a separate character; use ѐ (U+0450) and ѝ (U+045D)",
            "Надредениот знак е одвоен од буквата; се пишува ѐ (U+0450) и ѝ (U+045D)",
            words[0] if words else "",
        )


def check_letters(texts: Comparison) -> Iterator[Finding]:
    """Words that mix two alphabets, and letters that Macedonian does not have."""
    for word in dict.fromkeys(_WORD.findall(texts.prose)):
        latin, cyrillic = _letters_of("LATIN", word), _letters_of("CYRILLIC", word)
        if latin and cyrillic:
            fewer = latin if len(latin) <= len(cyrillic) else cyrillic
            letters = ", ".join(f"{letter} is U+{ord(letter):04X}" for letter in dict.fromkeys(fewer))
            codes = ", ".join(f"{letter} е U+{ord(letter):04X}" for letter in dict.fromkeys(fewer))
            yield error(
                f"„{word}“ mixes Latin and Cyrillic: {letters}",
                f"Во „{word}“ се измешани латиница и кирилица: {codes}",
                word,
            )
        if word in texts.english:  # the name of a language, such as Русский
            continue
        for letter in cyrillic:
            if letter.lower() not in _ALPHABET:
                yield error(
                    f"„{letter}“ in „{word}“ is not a Macedonian letter",
                    f"„{letter}“ во „{word}“ не е македонска буква",
                    word,
                )


def _letters_of(script: str, word: str) -> list[str]:
    return [letter for letter in word if script in unicodedata.name(letter, "")]


def check_single_vowels(texts: Comparison) -> Iterator[Finding]:
    """The words „а“, „е“ and „о“ typed with a Latin letter."""
    if not _CYRILLIC.search(texts.prose):
        return
    english_words = _latin_words(texts.english)
    for vowel in _SINGLE_LATIN_VOWEL.findall(texts.prose):
        if vowel not in english_words:
            yield error(f'the word "{vowel}" is a Latin letter', f"Зборот „{vowel}“ е латинична буква", vowel)


def check_english_words(texts: Comparison) -> Iterator[Finding]:
    """English words in a Macedonian sentence, if they are not in brackets or in the glossary."""
    if not _CYRILLIC.search(texts.prose):
        return
    allowed = {word for term in texts.terms for word in re.findall(r"[a-z]+", term.macedonian)}
    left_over = _latin_words(texts.english) - allowed
    candidates = _LATIN_WORD.findall(_IN_BRACKETS_OR_PROTOCOL.sub(" ", texts.prose))
    found = [word for word in dict.fromkeys(candidates) if word in left_over]
    if found:
        words = ", ".join(found)
        yield warning(f"English words left: {words}", f"Останаа англиски зборови: {words}", found[0])


def _latin_words(text: str) -> set[str]:
    return {word.lower() for word in re.findall(r"[A-Za-z]+", text)}


def check_spelling(texts: Comparison) -> Iterator[Finding]:
    return check_wording(texts.plain)


def check_untranslated(texts: Comparison) -> Iterator[Finding]:
    if texts.english != texts.macedonian:
        return
    if re.search(r"\b[a-z]{3,}", replace_placeholders(texts.english, "")):
        yield warning("the text is still English", "Текстот сѐ уште е на англиски", texts.macedonian)


# ---------------------------------------------------------------- punctuation, spaces and capitals


def check_quotation_marks(texts: Comparison) -> Iterator[Finding]:
    match = _WRONG_QUOTES.search(texts.plain)
    if match:
        yield warning("the quotation marks are „ and “", "Наводниците се „ и “", match.group())


def check_end_signs(texts: Comparison) -> Iterator[Finding]:
    """A colon, a question mark or an ellipsis at the end of only one of the texts."""
    if not (texts.english_end and texts.macedonian_end):
        return
    for sign in ":?…":
        in_english = texts.english_end == sign
        if in_english != (texts.macedonian_end == sign):
            fragment = "" if in_english else _last_word_with(sign, texts.macedonian)
            yield warning(
                f'the English {"ends" if in_english else "does not end"} with "{sign}"',
                f"Англискиот текст {'завршува' if in_english else 'не завршува'} со „{sign}“",
                fragment,
            )


def check_full_stop(texts: Comparison) -> Iterator[Finding]:
    ends = (texts.english_end, texts.macedonian_end)
    if not all(ends) or "!" in ends or len(texts.english) <= 4:
        return
    in_english = texts.english_end == "."
    if in_english != (texts.macedonian_end == "."):
        fragment = "" if in_english else _last_word_with(".", texts.macedonian)
        yield warning(
            f"the English {'ends' if in_english else 'does not end'} with a full stop",
            f"Англискиот текст {'завршува' if in_english else 'не завршува'} со точка",
            fragment,
        )


def check_exclamation_mark(texts: Comparison) -> Iterator[Finding]:
    if texts.macedonian_end == "!" and texts.english_end != "!":
        yield warning(
            "an exclamation mark that the English does not have",
            "Во англискиот текст нема извичник",
            _last_word_with("!", texts.macedonian),
        )


def _last_word_with(sign: str, text: str) -> str:
    """The last word that ends with the sign, so that a reader finds the right one of several signs."""
    written = r"(?:…|\.\.\.)" if sign == "…" else re.escape(sign)
    words = [match.group() for match in re.finditer(rf"[^\s<>{{}}]*{written}", text)]
    return words[-1] if words else ""


def check_outer_spaces(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = texts.english, texts.macedonian
    at_start = len(english) - len(english.lstrip()) != len(macedonian) - len(macedonian.lstrip())
    at_end = len(english) - len(english.rstrip()) != len(macedonian) - len(macedonian.rstrip())
    if at_start or at_end:
        yield error(
            "the spaces at the start or the end differ",
            "Празните места на почетокот или на крајот се разликуваат",
        )


def check_first_letter(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = texts.english.lstrip(_OPENING_MARKS), texts.macedonian.lstrip(_OPENING_MARKS)
    if english[:1].isupper() and macedonian[:1].islower():
        first_word = _WORD.findall(macedonian)[0]
        yield warning(
            "the English starts with a capital letter", "Англискиот текст почнува со голема буква", first_word
        )


# ---------------------------------------------------------------- glossary


def check_terms(texts: Comparison) -> Iterator[Finding]:
    """Words that the glossary rejects, unless they are right for another term in the same text.

    check_spelling already reports the misspelled ones.
    """
    chosen = [term.macedonian for term in texts.terms]
    for term in texts.terms:
        for word in term.rejected_words:
            if len(word) < 3 or is_misspelled(word) or any(_find_word(text, word) for text in chosen):
                continue
            match = _find_word(texts.plain, word)
            if match:
                yield _rejected_word(term, word, match.group())


def _rejected_word(term: Term, word: str, fragment: str) -> Finding:
    message = Message(
        f'„{word}“ for "{term.english}" ({term.part_of_speech}): the glossary has „{term.macedonian}“',
        f"„{word}“ за „{term.english}“ ({_PARTS_OF_SPEECH[term.part_of_speech]}): "
        f"во поимникот е „{term.macedonian}“",
    )
    return Finding(Level.TERM, message, fragment)


def _find_word(text: str, word: str) -> re.Match[str] | None:
    return re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text, re.IGNORECASE)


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
