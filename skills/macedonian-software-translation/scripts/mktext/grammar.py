"""Grammar that is wrong whatever the English says: forms of verbs and short pronouns.

The rules about verbs know only the verbs in references/verbs.tsv, because the ending alone does not tell
a verb from a noun. To add a rule, write it as a function that returns a PatternRule and add it to
grammar_rules().

A rule stays silent where the text could be right. The docstrings say which mistakes it misses for that.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator, Mapping
from functools import cache

from mktext import verbs
from mktext.findings import Finding, Message
from mktext.letters import with_capitals_of
from mktext.patterns import Correction, PatternRule, any_of, error, first_hits, not_certain, warning
from mktext.verbs import Verb

# The start of a line, a sentence, a table cell or something in quotation marks, brackets or bold letters.
# In the middle of a sentence, a verb can have another subject.
_START = r"""(?:(?<=[.!?:\n•|] )|(?<=[„“"'(\[*_>])|(?<![^\n]))"""
_SHORT_PRONOUNS = r"(?:(?:го|ја|ги|му|ѝ|им|ми|ти|ни|ви|се|си|нѐ|ве|ме|те) )*"

# Endings of nouns with an article.
_FEMININE = r"\w+(?:ата|оста)"
_MASCULINE = r"\w+[^е\W]от"
_NEUTER = r"\w+(?:ото|ето)"
_PLURAL = r"\w+ите"
# These end as a feminine noun does, but are plural: „известувањата“, „својствата“, „складиштата“.
_PLURAL_IN_TA = r"\w+(?:њата|ствата|ствијата|иштата)|" + any_of(
    (
        "видеата правата правилата лицата писмата децата местата нештата делата телата имената јадрата "
        "огледалата знаменцата помагалата заглавјата подножјата подрачјата поглавјата "
        "менијата решенијата изданијата заглавијата сознанијата сценаријата радијата двата"
    ).split()
)
# „опцијата“, „верзијата“ and „категоријата“ are feminine, but „линијата“ ends as the plural „менијата“ does.
_FEMININE_OR_PLURAL = r"\w+[^цзсфгр\W]ијата"
# Words that end as if they had an article, and phrases that are no object.
_WITHOUT_ARTICLE = "|".join(
    (
        any_of(
            (
                "фото лото мото лето вето гето сето колкото толкото "
                "живот имот клот слот омот пивот џекпот доста проста "
                "сите дата рата метадата координата врата граната камата салата дебата "
                "плата претплата уплата исплата наплата доплата отплата "
                "богата позната непозната препозната прекината непрекината вметната прескокната притисната "
                "кликната започната подигната преподигната достигната постигната надмината преостаната "
                "наметната истакната замрзната совпадната симната избегната пристигната"
            ).split()
        ),
        r"\w*(?:[мот]бот|спот|пилот|[нп]шот)",  # „чатбот“, „скриншот“; but not „табот“
        any_of(("колегата", "судијата", "владиката", "луѓето")),  # „го колегата“ and „ги луѓето“ are right
        r"\w*нето",  # „непроменето“, „нето износ“; an adjective with an article ends in -ното
        r"\w+иот (?:пат|ден)",  # „следниот пат“: when, not what
    )
)
_DEFINITE = rf"(?!(?:{_WITHOUT_ARTICLE})\b)"

# Nouns that look like a wrong imperative: „the interruptions“, „the attempts“, „the transitions“.
_NOUNS_IN_ITE = frozenset({"прекините", "обидите", "премините"})
# Nouns that look like a statement: „Уредите ги пренесуваат сигналите“.
_NOUNS_LIKE_A_STATEMENT = frozenset(
    (
        "уредите промените измените замените размените потврдите најавите одјавите пријавите објавите "
        "обновите заштитите вратите"
    ).split()
)
# They also say that something ended or went on: „Заврши проверката“.
_ALSO_PAST_WITHOUT_AN_OBJECT = frozenset({"заврши", "продолжи"})

# „Дозволи апликациите во заднина да прикажуваат балончиња“: the noun is the subject of what follows.
_LETS_THE_NOUN_ACT = any_of(
    (
        "дозволи дозволете овозможи овозможете направи направете остави оставете "
        "спречи спречете почекај почекајте побарај побарајте постави поставете"
    ).split()
)


def check_grammar(text: str) -> Iterator[Finding]:
    """The first place in the text where each rule applies. The message has the correction, if any."""
    for hit in first_hits(grammar_rules(), text):
        correction = f": {hit.suggestion}" if hit.suggestion else ""
        message = Message(
            f"„{hit.found}“: {hit.advice.english}{correction}",
            f"„{hit.found}“: {hit.advice.macedonian}{correction}",
        )
        yield hit.rule.finding(message, hit.found, suggestion=hit.suggestion)


@cache
def grammar_rules() -> tuple[PatternRule, ...]:
    table = verbs.load()
    return (
        _perfective_prohibition(table),
        _imperative_after_a_particle(table),
        _form_that_does_not_exist(table),
        _statement_as_a_command(table),
        _missing_pronoun(table),
        _pronoun_that_does_not_agree(table),
        *_RULES_WITHOUT_THE_TABLE,
    )


# ---------------------------------------------------------------- forms of verbs


def _perfective_prohibition(table: Iterable[Verb]) -> PatternRule:
    """„Не додајте“ → „Не додавајте“.

    Only verbs whose imperative is no other form too: „ако не внесете“ is right. For the same reason the
    singular is not checked: „не отвори“ also says that somebody did not open it. „Ако не отстранете го“ lacks
    only a comma.
    """
    corrections = {
        verb.imperative_plural: verb.lasting_imperative_plural
        for verb in table
        if verb.has_pair and verb.imperative_plural != verb.present_plural
    }
    return error(
        rf"(?<!\bако )\bне {_SHORT_PRONOUNS}({any_of(corrections)})\b",
        Message("Prohibition with the wrong verb", "Забрана со погрешен глаголски вид"),
        Message(
            "after „не“ the command takes the imperfective verb", "по „не“ заповедта бара несвршен глагол"
        ),
        _replace_the_word(corrections),
    )


def _imperative_after_a_particle(table: Iterable[Verb]) -> PatternRule:
    """„да додајте“ → „да додадете“."""
    corrections = {
        verb.imperative_plural: verb.present_plural
        for verb in table
        if verb.imperative_plural != verb.present_plural
    }
    return error(
        rf"\b(?:да|ќе) (?:не )?{_SHORT_PRONOUNS}({any_of(corrections)})\b",
        Message("Imperative after „да“ or „ќе“", "Заповеден начин по „да“ или „ќе“"),
        Message("not the imperative here", "тука не оди заповеден начин"),
        _replace_the_word(corrections),
    )


def _form_that_does_not_exist(table: Iterable[Verb]) -> PatternRule:
    """„преземите“ → „преземете“: verbs in -е take -ете, but the singular „преземи“ suggests -ите.

    It misses the forms that are also nouns, as in „премините меѓу слајдовите“.
    """
    corrections = {
        f"{verb.imperative}те": verb.imperative_plural
        for verb in table
        if verb.imperative.endswith("и") and verb.perfective.endswith("е")
    }
    return error(
        rf"\b({any_of(corrections.keys() - _NOUNS_IN_ITE)})\b",
        Message("Verb form that does not exist", "Непостоечка глаголска форма"),
        Message("this form does not exist", "оваа форма не постои"),
        _replace_the_word(corrections),
    )


def _statement_as_a_command(table: Iterable[Verb]) -> PatternRule:
    """„Отворите го“ → „Отворете го“. Without a short pronoun it can be a noun:
    „Измените се зачувани“. It misses the verbs whose form is a common noun even before one.
    """
    corrections = {
        verb.present_plural: verb.imperative_plural
        for verb in table
        if verb.present_plural != verb.imperative_plural
    }
    return warning(
        rf"{_START}({any_of(corrections.keys() - _NOUNS_LIKE_A_STATEMENT)}) (?:го|ја|ги)\b",
        Message("Not the imperative", "Глаголот не е во заповеден начин"),
        Message("a command needs the imperative", "за заповед е потребен заповеден начин"),
        _replace_the_word(corrections),
    )


def _replace_the_word(corrections: Mapping[str, str]) -> Correction:
    """The match with another word in place of group 1, so that „Не го додајте“ keeps its „го“."""

    def correct(match: re.Match[str]) -> str:
        word = with_capitals_of(match[1], corrections[match[1].lower()])
        start, end = match.start(1) - match.start(), match.end(1) - match.start()
        return match.group()[:start] + word + match.group()[end:]

    return correct


# ---------------------------------------------------------------- short pronouns


def _missing_pronoun(table: Iterable[Verb]) -> PatternRule:
    """„Избриши албумот“ → „Избриши го албумот“.

    It misses a verb in the middle of a sentence, an object after another word („Избриши сега албумот“) and
    a noun before „да“, which can be the subject of the next verb: „Почекајте преземањето да заврши“.
    """
    commands = _imperatives(table) - _ALSO_PAST_WITHOUT_AN_OBJECT
    return warning(
        rf"{_START}(?<!(?:го|ја|ги)\n)(?!{_LETS_THE_NOUN_ACT} [^.!?]*\sда )({any_of(commands)})"
        rf" {_DEFINITE}({_FEMININE}|{_MASCULINE}|{_NEUTER}|{_PLURAL})\b(?! да\b)",
        Message("Short pronoun missing", "Недостасува кратка заменка"),
        Message(
            "a definite object also needs го, ја or ги before it",
            "пред определен предмет треба и го, ја или ги",
        ),
        lambda match: _with_pronoun(match[1], match[2]),
    )


def _pronoun_that_does_not_agree(table: Iterable[Verb]) -> PatternRule:
    """„Зачувај ја податоците“ → „Зачувај ги податоците“.

    „ги“ is right before two nouns in the singular: „Затвори ги прозорецот и картичката“. It misses „ги“
    before a feminine noun and „ја“ before a plural in -та, because these two end alike.
    """
    return warning(
        rf"\b({any_of(_imperatives(table))}) (?:"
        rf"го {_DEFINITE}(?P<not_masculine>{_FEMININE}|{_PLURAL})"
        rf"|ја {_DEFINITE}(?P<not_feminine>{_MASCULINE}|{_NEUTER}|{_PLURAL})"
        rf"|ги {_DEFINITE}(?P<not_plural>{_MASCULINE}|{_NEUTER})(?![^.!?]* и |,)"
        r")\b",
        Message("Short pronoun of another gender or number", "Кратка заменка од друг род или број"),
        Message("the pronoun does not agree with its noun", "заменката не се согласува со именката"),
        _agreeing_pronoun,
    )


def _agreeing_pronoun(match: re.Match[str]) -> str:
    return _with_pronoun(match[1], match["not_masculine"] or match["not_feminine"] or match["not_plural"])


def _with_pronoun(verb: str, noun: str) -> str:
    """„Избриши ја сликата“, or "" if the ending does not tell the gender and number of the noun."""
    pronoun = _pronoun_for(noun.lower())
    return f"{verb} {pronoun} {noun}" if pronoun else ""


def _pronoun_for(noun: str) -> str:
    if re.fullmatch(rf"{_PLURAL}|{_PLURAL_IN_TA}", noun):
        return "ги"
    if re.fullmatch(_FEMININE_OR_PLURAL, noun):
        return ""
    return "ја" if re.fullmatch(_FEMININE, noun) else "го"


def _imperatives(table: Iterable[Verb]) -> set[str]:
    return {form for verb in table for form in (verb.imperative, verb.imperative_plural)}


_RULES_WITHOUT_THE_TABLE = (
    # Not „Направивме се што можевме“, where „се“ stands for „сѐ“.
    warning(
        rf"{_START}(\w+вме) ((?:го|ја|ги|му|ѝ|им|ви|ве|се)(?: (?:го|ја|ги))?)\b(?! што\b)",
        Message("Short pronoun after the verb", "Кратка заменка по глаголот"),
        Message("the short pronoun stands before the verb", "кратката заменка стои пред глаголот"),
        lambda match: f"{match[2].lower()} {match[1].lower()}",
    ),
    warning(
        r"(?<!\bим )(?<!\bви )\bблагодар(?:име|ам) на (?:сите|\w+ите)\b",
        Message("„Благодариме на“ without „им“", "„Благодариме на“ без „им“"),
        Message("an indirect object also needs „им“", "предметот со „на“ бара и „им“"),
        lambda match: f"им {match.group()[:1].lower()}{match.group()[1:]}",
    ),
    warning(
        r"\b(?:за|од|на|до|кај|без|со) ((?:се|ни|не)кој) (?:што|кој)\b",
        Message("„секој“ after a preposition", "„Секој“ по предлог"),
        Message("after a preposition: секого, никого, некого", "по предлог: секого, никого, некого"),
        _replace_the_word({"секој": "секого", "никој": "никого", "некој": "некого"}),
    ),
    warning(
        r"\b(?:го|ја|ги) управува(?![чњн])\w*",
        Message("„управува“ without „со“", "„Управува“ без „со“"),
        Message("the verb takes „со“: управува со уредот", "глаголот бара „со“: управува со уредот"),
        not_certain,
    ),
    error(
        r"\bнај (\w{3,})\b",
        Message("„нај“ apart from its word", "„Нај“ напишано одвоено"),
        Message("„нај“ is written together with the word", "„нај“ се пишува заедно со зборот"),
        lambda match: f"нај{match[1]}",
    ),
)
