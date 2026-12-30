"""Cyrillic and Latin letters, and the letters that look the same in both."""

from __future__ import annotations

import re
import unicodedata

ALPHABET = frozenset("абвгдѓежзѕијклљмнњопрстќуфхцчџшѐѝ")
_WORD = re.compile(r"[^\W\d_]+")
_LATIN_RUN = re.compile(r"[A-Za-zÀ-ɏ]+")
# Without s and S: they look like ѕ, but are also typed for с.
_CYRILLIC_FOR_LATIN = str.maketrans("AaBEeHJjKkMOoPpCcTXxYyÈèÌì", "АаВЕеНЈјКкМОоРрСсТХхУуЀѐЍѝ")
_LATIN_FOR_CYRILLIC = str.maketrans("АаВЕеНЈјКМОоРрСсТХхУу", "AaBEeHJjKMOoPpCcTXxYy")


def letters_of(script: str, word: str) -> list[str]:
    """The letters of the word that belong to the script, such as LATIN or CYRILLIC."""
    return [letter for letter in word if script in unicodedata.name(letter, "")]


def has_clean_words(text: str) -> bool:
    """Whether each word is in one alphabet, and each Cyrillic word has only Macedonian letters."""
    words = [match.group() for match in _WORD.finditer(text)]
    return all(ALPHABET.issuperset(word.lower()) or not letters_of("CYRILLIC", word) for word in words)


def in_one_alphabet(word: str, english_words: set[str]) -> str:
    """The word with its lookalike letters replaced, or "" if it is not certain which word was meant."""
    latin = word.translate(_LATIN_FOR_CYRILLIC)
    if len(letters_of("LATIN", word)) > len(letters_of("CYRILLIC", word)) and latin.lower() in english_words:
        return latin
    cyrillic = word.translate(_CYRILLIC_FOR_LATIN)
    return "" if _has_latin_stem(word, english_words) or not has_clean_words(cyrillic) else cyrillic


def _has_latin_stem(word: str, english_words: set[str]) -> bool:
    """Whether a part was meant in Latin, as in „Macот“ or „POPот“."""
    parts = [match.group() for match in _LATIN_RUN.finditer(word)]
    return any(
        len(part) > 1 and (part.lower() in english_words or (part.isupper() and not word.isupper()))
        for part in parts
    )


def with_capitals_of(written: str, correct: str) -> str:
    """The correct words with a capital letter, or all in capitals, if the written ones are so."""
    if written.isupper() and len(written) > 3:
        return correct.upper()
    return correct[:1].upper() + correct[1:] if written[:1].isupper() else correct
