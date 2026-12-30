"""Decide where the word from the glossary can replace a rejected one without a change to the sentence."""

from __future__ import annotations

import re

from mktext.comparison import Comparison
from mktext.glossary import Term
from mktext.letters import with_capitals_of

# In a sentence these can have another sense, for which the word from the glossary is wrong.
_WORDS_WITH_OTHER_SENSES = frozenset(
    {
        "внимание",  # attention
        "дозвола",  # permission
        "должина",  # length
        "наставка",  # file extension
        "недела",  # Sunday
        "објавен",  # published
        "параметри",  # parameters
        "последен",  # last
        "препознавање лица",  # face recognition
        "проверка",  # check
        "работа",  # work
        "содржина",  # content
        "страна",  # side
    }
)
_PREPOSITION = r"(?:без|во|до|за|кај|како|кон|меѓу|на|над|низ|од|по|под|преку|при|со|според)"
_AFTER_THE_HEAD = re.compile(rf"\s{_PREPOSITION}\s.*")
_PREPOSITION_NEXT = re.compile(rf"\s*{_PREPOSITION}\b")
_MARKS_AROUND = '.:…!?"„“'


def suggest_term(term: Term, match: re.Match[str], texts: Comparison) -> str:
    """The word from the glossary in place of the match, or "" if the sentence may need another form."""
    written = match.group()
    if _has_ending(match) or _is_rejected_for_another_term(written, term, texts):
        return ""
    if not (_is_the_whole_text(term, written, texts) or _fits_the_sentence(term, match)):
        return ""
    chosen = _without_capital(term.macedonian) if written.islower() else term.macedonian
    return with_capitals_of(written, chosen)


def _without_capital(phrase: str) -> str:
    """The phrase with a small first letter; an abbreviation such as PIN stays as it is."""
    return phrase[:1].lower() + phrase[1:] if phrase[1:2].islower() else phrase


def _has_ending(match: re.Match[str]) -> bool:
    """Whether an article is attached, as in „УРЛ-то“ and „PIN-от“."""
    is_followed = match.string.startswith("-", match.end())
    return is_followed or match.group().lower().endswith(("-от", "-та", "-то", "-ите"))


def _is_rejected_for_another_term(written: str, term: Term, texts: Comparison) -> bool:
    """Whether two terms of the text reject the word and choose different ones instead."""
    return any(
        other.macedonian != term.macedonian
        and written.lower() in [word.lower() for word in other.rejected_words]
        for other in texts.terms
    )


def _is_the_whole_text(term: Term, written: str, texts: Comparison) -> bool:
    """Whether both texts are only this word, as on a button. A space beside it means a longer sentence."""
    english, macedonian = texts.english.strip(_MARKS_AROUND), texts.macedonian.strip(_MARKS_AROUND)
    return english.lower() == term.english.lower() and macedonian == written


def _fits_the_sentence(term: Term, match: re.Match[str]) -> bool:
    written = match.group()
    if written.lower() in _WORDS_WITH_OTHER_SENSES or (written.isupper() and len(written) <= 3):
        return False
    if term.part_of_speech == "noun":
        kind = _agreement(written)
        return bool(kind) and kind == _agreement(term.macedonian)
    if term.part_of_speech == "adjective":
        chosen_is_masculine = _agreement(term.macedonian) == "masculine" or term.macedonian.endswith("чки")
        return chosen_is_masculine and _agreement(written) == "masculine"
    return term.part_of_speech == "verb" and _is_same_command(term, match)


def _is_same_command(term: Term, match: re.Match[str]) -> bool:
    """Whether both are an imperative that opens the text and takes an object in the same way.

    Elsewhere the same form can be another one: „да се постави“.
    """
    words, chosen_words = match.group().split(), term.macedonian.split()
    is_at_start = not match.string[: match.start()].strip(_MARKS_AROUND + " \n")
    are_imperatives = words[0].lower().endswith(("и", "ј")) and chosen_words[0].endswith(("и", "ј"))
    has_preposition = _PREPOSITION_NEXT.match(match.string, match.end())
    return is_at_start and are_imperatives and len(words) == len(chosen_words) and not has_preposition


def _agreement(noun_phrase: str) -> str:
    """Which words agree with the noun: its gender, or "plural"; "" if the ending does not tell."""
    head = _AFTER_THE_HEAD.sub("", noun_phrase.lower()).split()[-1]
    if head.endswith(("и", "ња")):
        return "plural"
    if head.endswith(("а", "ност")):
        return "feminine"
    if head.endswith(("е", "о")):
        return "neuter"
    return "masculine" if re.search(r"[бвгдѓжзѕјклљмнњпрстќфхцчџш]$", head) else ""
