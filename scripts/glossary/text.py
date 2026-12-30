"""Comparing and cleaning short texts."""

import re
from collections.abc import Iterator


def one_line(text: str) -> str:
    return " ".join(text.split())


def normalized(text: str) -> str:
    """The text as it is compared: small letters and single spaces."""
    return one_line(text.lower())


def variants(term: str) -> set[str]:
    """'a/b' and 'a / b' are written for pairs such as вклучи/исклучи; compare the whole and the parts."""
    whole = normalized(term)
    parts = (part.strip() for part in whole.split("/"))
    return {whole, *(part for part in parts if part)}


def has_word(term: str, text: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(normalized(term))}(?![\w-])", normalized(text)) is not None


def mixed_scripts(text: str) -> Iterator[str]:
    """Describe each word that has both Cyrillic and Latin letters; they often look the same."""
    for word in re.findall(r"[^\W\d_]+", text):
        letters = {letter for letter in word if letter.isalpha()}
        cyrillic = {letter for letter in letters if "\u0400" <= letter <= "\u04ff"}
        latin = letters - cyrillic
        if cyrillic and latin:
            yield f"'{word}' mixes Cyrillic with the Latin letter(s) {' '.join(sorted(latin))}"
