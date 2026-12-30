"""The checks of one pair of texts.

To add a check, put the title of its rule in catalog.py, write a function here and add it to CHECKS.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import replace

from mktext import catalog
from mktext.comparison import Comparison, compare
from mktext.findings import Finding, Level, Message, Rule
from mktext.glossary import Term
from mktext.grammar import check_grammar
from mktext.icu_rules import check_icu
from mktext.letters import ALPHABET, has_clean_words, in_one_alphabet, letters_of
from mktext.placeholders import Placeholder, placeholders, tags
from mktext.small_names import is_small_name
from mktext.term_suggestion import suggest_term
from mktext.wording import check_wording, is_misspelled

_CYRILLIC = re.compile(r"[Ѐ-ӿ]")
_WORD = re.compile(r"[^\W\d_]+")
_WORD_WITH_LOOSE_ACCENT = re.compile(r"\w+[\u0300-\u036f][\w\u0300-\u036f]*")
_SINGLE_LATIN_VOWEL = re.compile(r"(?<![\w-])[aeo](?![\w-])")
_CYRILLIC_VOWELS = {"a": "а", "e": "е", "o": "о"}
_LATIN_WORD = re.compile(r"(?<![\w-])[a-z]{4,}(?![\w-])")
_ENGLISH_WORD = re.compile(r"(?<![\w-])[a-z]{3,}(?!\w)")
_FORMATS = frozenset("css csv doc gif html img jpg jpeg json ltr pdf png rtl svg txt url xml zip".split())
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
    findings = (_with_exact_pieces(finding, comparison) for run in CHECKS for finding in run(comparison))
    return list(dict.fromkeys(findings))


def _with_exact_pieces(finding: Finding, texts: Comparison) -> Finding:
    """Without the pieces that are not in the texts as they are written.

    A fragment can have a tag or a placeholder inside, and an ICU argument can be more than {name}.
    """
    if finding.fragment not in texts.macedonian:
        finding = replace(finding, fragment="", suggestion="")
    return finding if finding.missing in texts.english else replace(finding, missing="")


# ---------------------------------------------------------------- placeholders and tags


def check_messages(texts: Comparison) -> Iterator[Finding]:
    """The arguments, branches and plural forms of ICU messages."""
    if texts.icu_problem:
        yield catalog.BROKEN_ICU.finding(
            Message(
                f"the ICU message is broken: {texts.icu_problem.english}",
                f"ICU-пораката е неисправна: {texts.icu_problem.macedonian}",
            )
        )
    if texts.icu_pair:
        yield from check_icu(texts.icu_pair.english, texts.icu_pair.macedonian)


def check_placeholders(texts: Comparison) -> Iterator[Finding]:
    if texts.uses_icu:
        return
    english, macedonian = placeholders(texts.english), placeholders(texts.macedonian)
    missing = {place: english[place] for place in sorted(english.keys() - macedonian.keys())}
    extra = {place: macedonian[place] for place in sorted(macedonian.keys() - english.keys())}
    for written in missing.values():
        is_missing = texts.english.count(written) > texts.macedonian.count(written)
        rule = catalog.MISSING_PLACEHOLDER if is_missing else catalog.PLACEHOLDER_ORDER
        yield rule.finding(
            Message(f"{written} is missing", f"Недостасува {written}"), missing=written if is_missing else ""
        )
    for placeholder, written in extra.items():
        is_extra = texts.macedonian.count(written) > texts.english.count(written)
        rule = catalog.EXTRA_PLACEHOLDER if is_extra else catalog.PLACEHOLDER_ORDER
        yield rule.finding(
            _extra_placeholder(placeholder, written),
            written,
            suggestion=_misspelled_placeholder(list(missing.values()), list(extra.values())),
        )


def _extra_placeholder(placeholder: Placeholder, written: str) -> Message:
    if placeholder.is_numbered:
        return Message(
            f"{written} is not in the English, or is in another place than there: number them, as in %2$s",
            f"Во англискиот текст нема {written} или е на друго место; потребни се броеви, како во %2$s",
        )
    return Message(f"{written} is not in the English", f"Во англискиот текст нема {written}")


def _misspelled_placeholder(missing: list[str], extra: list[str]) -> str:
    """The missing placeholder, if it is the only one and the text has only one wrong one in its place."""
    if len(missing) != 1 or len(extra) != 1:
        return ""
    is_same_notation = ("$" in missing[0]) == ("$" in extra[0])  # not %s for %2$s
    return missing[0] if is_same_notation else ""


def check_tags(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = tags(texts.english), tags(texts.macedonian)
    missing = [tag for tag in english if tag not in macedonian]
    extra = [tag for tag in macedonian if tag not in english]
    if missing or extra:
        yield catalog.DIFFERENT_TAGS.finding(
            _different_tags(missing, extra),
            macedonian[extra[0]] if extra else "",
            missing=english[missing[0]] if missing else "",
        )


def _different_tags(missing: Sequence[str], extra: Sequence[str]) -> Message:
    parts: list[Message] = []
    if missing:
        verb = "Недостасуваат" if len(missing) > 1 else "Недостасува"
        parts.append(Message(f"missing tags: {_as_written(missing)}", f"{verb} {_as_written(missing)}"))
    if extra:
        name = "вишок" if missing else "Вишок"
        parts.append(Message(f"extra tags: {_as_written(extra)}", f"{name}: {_as_written(extra)}"))
    return Message("; ".join(part.english for part in parts), "; ".join(part.macedonian for part in parts))


def _as_written(tag_names: Sequence[str]) -> str:
    """„<b“ and „</b“ as „<b>, </b>“."""
    return ", ".join(f"{name}>" for name in tag_names)


# ---------------------------------------------------------------- letters and words


def check_accents(texts: Comparison) -> Iterator[Finding]:
    if not unicodedata.is_normalized("NFC", texts.plain):
        words = _WORD_WITH_LOOSE_ACCENT.findall(texts.macedonian)
        word = words[0] if words else ""
        yield catalog.LOOSE_ACCENT.finding(
            Message(
                "an accent is a separate character; use ѐ (U+0450) and ѝ (U+045D)",
                "Надредениот знак е одвоен од буквата; се пишува ѐ (U+0450) и ѝ (U+045D)",
            ),
            word,
            suggestion=_only_if_correct(unicodedata.normalize("NFC", word)),
        )


def check_letters(texts: Comparison) -> Iterator[Finding]:
    """Words that mix two alphabets, and letters that Macedonian does not have."""
    english_words = _latin_words(texts.english)
    for word in dict.fromkeys(_WORD.findall(texts.prose)):
        latin, cyrillic = letters_of("LATIN", word), letters_of("CYRILLIC", word)
        if latin and cyrillic:
            fewer = latin if len(latin) <= len(cyrillic) else cyrillic
            letters = ", ".join(f"{letter} is U+{ord(letter):04X}" for letter in dict.fromkeys(fewer))
            codes = ", ".join(f"{letter} е U+{ord(letter):04X}" for letter in dict.fromkeys(fewer))
            yield catalog.MIXED_ALPHABETS.finding(
                Message(
                    f"„{word}“ mixes Latin and Cyrillic: {letters}",
                    f"Во „{word}“ се измешани латиница и кирилица: {codes}",
                ),
                word,
                suggestion=_only_if_correct(in_one_alphabet(word, english_words)),
            )
        if word in texts.english:  # the name of a language, such as Русский
            continue
        for letter in cyrillic:
            if letter.lower() not in ALPHABET:
                message = Message(
                    f"„{letter}“ in „{word}“ is not a Macedonian letter",
                    f"„{letter}“ во „{word}“ не е македонска буква",
                )
                yield catalog.FOREIGN_LETTER.finding(message, word)


def _only_if_correct(word: str) -> str:
    """The suggested word, or "" if it would be another mistake."""
    return word if has_clean_words(word) and not is_misspelled(word) else ""


def check_single_vowels(texts: Comparison) -> Iterator[Finding]:
    """The words „а“, „е“ and „о“ typed with a Latin letter."""
    if not _CYRILLIC.search(texts.prose):
        return
    english_words = _latin_words(texts.english)
    for vowel in _SINGLE_LATIN_VOWEL.findall(texts.prose):
        if vowel not in english_words:
            message = Message(f'the word "{vowel}" is a Latin letter', f"Зборот „{vowel}“ е латинична буква")
            yield catalog.LATIN_VOWEL.finding(message, vowel, suggestion=_CYRILLIC_VOWELS[vowel])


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
        message = Message(f"English words left: {words}", f"Останаа англиски зборови: {words}")
        yield catalog.ENGLISH_WORDS.finding(message, found[0])


def _latin_words(text: str) -> set[str]:
    return {word.lower() for word in re.findall(r"[A-Za-z]+", text)}


def check_spelling(texts: Comparison) -> Iterator[Finding]:
    return check_wording(texts.plain)


def check_verbs_and_pronouns(texts: Comparison) -> Iterator[Finding]:
    return check_grammar(texts.plain)


def check_untranslated(texts: Comparison) -> Iterator[Finding]:
    if texts.english != texts.macedonian:
        return
    if any(word not in _FORMATS for word in _ENGLISH_WORD.findall(texts.prose)):
        message = Message("the text is still English", "Текстот сѐ уште е на англиски")
        yield catalog.UNTRANSLATED.finding(message, texts.macedonian)


# ---------------------------------------------------------------- punctuation, spaces and capitals


def check_quotation_marks(texts: Comparison) -> Iterator[Finding]:
    match = _WRONG_QUOTES.search(texts.plain)
    if match:
        message = Message("the quotation marks are „ and “", "Наводниците се „ и “")
        yield catalog.QUOTATION_MARKS.finding(message, match.group(), suggestion=_right_quotes(match))


def _right_quotes(match: re.Match[str]) -> str:
    """The match with „ and “, or "" if the marks do not form a pair."""
    before, written = match.string[: match.start()], match.group()
    if written == "”":
        other_marks = re.findall('[„“”"]', before)
        return "“" if other_marks and other_marks[-1] == "„" else ""
    quoted = written[1:-1]
    is_pair = before.count('"') % 2 == 0 and not before[-1:].isalnum() and quoted == quoted.strip()
    return f"„{quoted}“" if is_pair and not re.search("[„“”]", quoted) else ""


def check_end_signs(texts: Comparison) -> Iterator[Finding]:
    """A colon, a question mark or an ellipsis at the end of only one of the texts."""
    if not (texts.english_end and texts.macedonian_end):
        return
    for sign in ":?…":
        in_english = texts.english_end == sign
        if in_english != (texts.macedonian_end == sign):
            message = Message(
                f'the English {"ends" if in_english else "does not end"} with "{sign}"',
                f"Англискиот текст {'завршува' if in_english else 'не завршува'} со „{sign}“",
            )
            if in_english:
                written = sign if sign in texts.english else "..."
                yield catalog.MISSING_END_SIGN.finding(message, missing=written)
            else:
                yield catalog.EXTRA_END_SIGN.finding(message, _last_word_with(sign, texts.macedonian))


def check_full_stop(texts: Comparison) -> Iterator[Finding]:
    ends = (texts.english_end, texts.macedonian_end)
    if not all(ends) or "!" in ends or len(texts.english) <= 4:
        return
    in_english = texts.english_end == "."
    if in_english != (texts.macedonian_end == "."):
        message = Message(
            f"the English {'ends' if in_english else 'does not end'} with a full stop",
            f"Англискиот текст {'завршува' if in_english else 'не завршува'} со точка",
        )
        if in_english:
            yield catalog.MISSING_FULL_STOP.finding(message, missing=".")
        else:
            yield catalog.EXTRA_FULL_STOP.finding(message, _last_word_with(".", texts.macedonian))


def check_exclamation_mark(texts: Comparison) -> Iterator[Finding]:
    if texts.macedonian_end == "!" and texts.english_end != "!":
        message = Message(
            "an exclamation mark that the English does not have", "Во англискиот текст нема извичник"
        )
        yield catalog.EXTRA_EXCLAMATION_MARK.finding(message, _last_word_with("!", texts.macedonian))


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
        yield catalog.OUTER_SPACES.finding(
            Message(
                "the spaces at the start or the end differ",
                "Празните места на почетокот или на крајот се разликуваат",
            )
        )


def check_first_letter(texts: Comparison) -> Iterator[Finding]:
    english, macedonian = texts.english.lstrip(_OPENING_MARKS), texts.macedonian.lstrip(_OPENING_MARKS)
    if english[:1].isupper() and macedonian[:1].islower() and not is_small_name(texts.english):
        first_word = _WORD.findall(macedonian)[0]
        yield catalog.SMALL_FIRST_LETTER.finding(
            Message("the English starts with a capital letter", "Англискиот текст почнува со голема буква"),
            first_word,
            suggestion=_with_first_capital(first_word, texts),
        )


def _with_first_capital(word: str, texts: Comparison) -> str:
    """The word with a capital, or "" for a name such as iPhone, and for a word that can be a name.

    Macedonian writes many English names with a small letter: "Muharram" is „мухарем“. Such a name often
    stands alone, so the text has to be a phrase or have a word from the glossary.
    """
    is_phrase = bool(texts.terms) or bool(re.search(r"\s[a-z]{2}", texts.english))
    if not is_phrase or not ALPHABET.issuperset(word):
        return ""
    return _only_if_correct(word[:1].upper() + word[1:])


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
                title = f"{word} → {term.macedonian}"
                rule = Rule(Level.TERM, Message(title, title))
                yield rule.finding(
                    _rejected_word(term, word), match.group(), suggestion=suggest_term(term, match, texts)
                )


def _rejected_word(term: Term, word: str) -> Message:
    return Message(
        f'„{word}“ for "{term.english}" ({term.part_of_speech}): the glossary has „{term.macedonian}“',
        f"„{word}“ за „{term.english}“ ({_PARTS_OF_SPEECH[term.part_of_speech]}): "
        f"во поимникот е „{term.macedonian}“",
    )


def _find_word(text: str, word: str) -> re.Match[str] | None:
    return re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text, re.IGNORECASE)


Check = Callable[[Comparison], Iterator[Finding]]

CHECKS: tuple[Check, ...] = (
    check_messages,
    check_placeholders,
    check_tags,
    check_accents,
    check_letters,
    check_single_vowels,
    check_english_words,
    check_spelling,
    check_verbs_and_pronouns,
    check_quotation_marks,
    check_end_signs,
    check_full_stop,
    check_exclamation_mark,
    check_outer_spaces,
    check_first_letter,
    check_untranslated,
    check_terms,
)
