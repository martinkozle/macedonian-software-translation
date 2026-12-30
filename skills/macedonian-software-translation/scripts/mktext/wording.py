"""Spelling and wording that is wrong whatever the English says."""

from __future__ import annotations

import re
from collections.abc import Iterator

from mktext.findings import Finding, Level, Message
from mktext.patterns import Correction, always, error, first_hits, warning

# After these words a form in -дади stands for „додаде“, not for the imperative.
_PARTICLE_BEFORE = re.compile(r"\b(?:да|ќе|би|не|се|си|го|ја|ги|му|ѝ|им|ме|те|нѐ|ве)\s+$", re.IGNORECASE)
_PART_OF_A_VERB_BEFORE = re.compile(r"\b(?:би|ќе|да|е|има|нема|беше)\s+$", re.IGNORECASE)
_ENDS_IN_ONE = re.compile(r"(?<!1)1 $")
_SERBIAN_WORDS = {
    # Not „све“ (сѐ or сите) and not „подешавање“ (its adjectives would have to change too).
    "сутра": "утре",
    "вечерас": "вечерва",
    "тачно": "точно",
    "уствари": "всушност",
    "пречица": "кратенка",
    "пречици": "кратенки",
    "подешавања": "поставки",
    "обавештење": "известување",
    "обавештења": "известувања",
}
# Not every word in capitals, because many of them are names, which take no hyphen.
_ABBREVIATIONS = (
    "PIN|URL|IP|QR|SIM|USB|XML|PDF|HTML|JSON|CSV|API|AI|ZIP|SMS|MMS|GPS|DNS|VPN|HTTPS?|SSL|TLS|NFC"
    "|GIF|PNG|JPEG|MAC|SSH|FTP|LDAP|RSS"
)
# Nouns with their endings, because „функционира“ and „форматира“ take no hyphen.
_NOUNS_AFTER_AN_ABBREVIATION = (
    r"(?:код|уред|уредувач|документ|клуч|адресар|сервер|сертификат|токен|формат|модел)(?:от|а|и|ите|[ое]ви|[ое]вите)?"
    r"|(?:адрес|датотек|картичк|порак|врск|мреж|ознак|содржин)(?:а|ата|и|ите)"
    r"|функци(?:ја|јата|и|ите)|(?:код|формат)ирање(?:то)?"
)


def _text_before(match: re.Match[str]) -> str:
    return match.string[: match.start()]


def _text_after(match: re.Match[str]) -> str:
    return match.string[match.end() :]


def _imperative(match: re.Match[str]) -> str:
    """„додади“ → „додај“, „создадите“ → „создајте“."""
    if _PARTICLE_BEFORE.search(_text_before(match)):
        return ""
    return re.sub(r"ди(те)?$", r"ј\1", match.group().lower())


def _with_start(correct: str, *, instead_of: str) -> Correction:
    """The same word with another start, whatever its ending: „превземете“ → „преземете“."""
    return lambda match: correct + match.group().lower()[len(instead_of) :]


def _support(match: re.Match[str]) -> str:
    """„подржува“ → „поддржува“, „подршката“ → „поддршката“, „подржка“ → „поддршка“."""
    word = match.group().lower()
    if re.match(r"подр[жш]к", word):
        return "поддршк" + word[len("подршк") :]
    return "под" + word[len("по") :] if word.startswith("подрж") else ""


def _separate_negation(match: re.Match[str]) -> str:
    """„неможете“ → „не можете“."""
    return "не " + match.group().lower()[len("не") :]


def _still(match: re.Match[str]) -> str:
    """„сѐ уште“, except before a comparative: „се уште побрзо“ is "even faster"."""
    return "" if _text_after(match).startswith(" по") else "сѐ уште"


def _serbian(match: re.Match[str]) -> str:
    return _SERBIAN_WORDS.get(match.group().lower(), "")


def _any(match: re.Match[str]) -> str:
    """„било кој“ → „кој било“, except where „било“ is a form of the verb „сум“."""
    if _PART_OF_A_VERB_BEFORE.search(_text_before(match)):
        return ""
    return f"{match.group().split()[-1].lower()} било"


def _counted_plural(match: re.Match[str]) -> str:
    """„денови“ → „дена“, except after a number such as 21, which takes the singular."""
    if _ENDS_IN_ONE.search(_text_before(match)):
        return ""
    return {"денови": "дена", "часови": "часа"}[match.group().lower()]


def _article_on_a_noun(match: re.Match[str]) -> str:
    """Only for PIN: „кодот“ has the same gender, „адресата“ would not agree with „URL-то“."""
    return "PIN-кодот" if match.group().lower() == "pin-от" else ""


def _with_hyphen(match: re.Match[str]) -> str:
    return match.group().replace(" ", "-")


def _ellipsis(match: re.Match[str]) -> str:
    is_longer = _text_before(match).endswith(".") or _text_after(match).startswith(".")
    return "" if is_longer else "…"


def _short_dash(match: re.Match[str]) -> str:
    """Only between spaces; a dash without them also needs the spaces."""
    before, after = _text_before(match), _text_after(match)
    return "–" if before[-1:].isspace() and after[:1].isspace() else ""


WORDING_RULES = (
    error(
        r"\b(?:до|соз|пре|из|про|об)дади(?:те)?\b|\bсоздади(?:те)?\b",
        Message("Imperative: -дај, not -дади", "Заповеден начин: -дај, а не -дади"),
        Message(
            "the imperative ends in -дај: додај, создај", "заповедниот начин завршува на -дај: додај, создај"
        ),
        _imperative,
    ),
    error(
        r"\bпревзе[мд]\w*",
        Message("„преземи“ is written without „в“", "„Преземи“ се пишува без „в“"),
        Message("without „в“: преземи, преземање", "се пишува без „в“: преземи, преземање"),
        _with_start("през", instead_of="превз"),
    ),
    error(
        r"\bпо(?:држ|дрш)\w*",
        Message("„поддршка“ is written with two „д“", "„Поддршка“ се пишува со две „д“"),
        Message("with two „д“: поддршка, поддржува", "се пишува со две „д“: поддршка, поддржува"),
        _support,
    ),
    error(
        r"\bпредплат\w*",
        Message("„претплата“ is written with „т“", "„Претплата“ се пишува со „т“"),
        Message("with „т“: претплата, претплати се", "се пишува со „т“: претплата, претплати се"),
        _with_start("претплат", instead_of="предплат"),
    ),
    error(
        r"\bподсет(?:ни|ув)\w*",
        Message("„потсетник“ is written with „т“", "„Потсетник“ се пишува со „т“"),
        Message("with „т“: потсетник, потсетува", "се пишува со „т“: потсетник, потсетува"),
        _with_start("потсет", instead_of="подсет"),
    ),
    error(
        r"\bвидџет\w*",
        Message("„виџет“ is written without „д“", "„Виџет“ се пишува без „д“"),
        Message("without „д“: виџет", "се пишува без „д“: виџет"),
        _with_start("виџет", instead_of="видџет"),
    ),
    error(
        r"\bнемож(?:е|ам|ат|еш|еме|ете|еше)\b|\bнеуспеа(?:в|вме|вте|ја)?\b",
        Message("„не“ is written apart from the verb", "„Не“ се пишува одвоено од глаголот"),
        Message("„не“ stands apart from the verb", "„не“ се пишува одвоено од глаголот"),
        _separate_negation,
    ),
    error(
        r"\bсеуште\b",
        Message("„сѐ уште“ is two words", "„Сѐ уште“ се пишува одвоено"),
        Message("write „сѐ уште“", "се пишува „сѐ уште“"),
        _still,
    ),
    warning(
        r"\bсе уште\b(?! по)",
        Message("„сѐ уште“ has an accent", "„Сѐ уште“ се пишува со надреден знак"),
        Message('"still" and "yet" are „сѐ уште“', "„still“ и „yet“ се преведуваат со „сѐ уште“"),
        _still,
    ),
    error(
        r"\bво предвид\b",
        Message("„предвид“ is written without „во“", "„Предвид“ се пишува без „во“"),
        Message("write „предвид“ without „во“", "се пишува „предвид“, без „во“"),
        always("предвид"),
    ),
    warning(  # „Закажи за сега“ is right
        r"\bза сега\b",
        Message("„засега“ is one word", "„Засега“ се пишува заедно"),
        Message("write „засега“", "се пишува „засега“"),
        always("засега"),
    ),
    error(
        r"\bда ли\b",
        Message("„дали“ is one word", "„Дали“ се пишува заедно"),
        Message("write „дали“", "се пишува „дали“"),
        always("дали"),
    ),
    error(
        r"\b(?:све|сутра|вечерас|тачно|уствари|пречиц[аи]|подешавањ[ае]|обавештењ[ае])\b",
        Message("Serbian word", "Српски збор"),
        Message("this is Serbian", "ова е српски збор"),
        _serbian,
    ),
    warning(
        r"\bбило (?:кој|која|кое|кои|каков|каква|какво|какви|што|каде|кога|кого|чиј)\b",
        Message("„кој било“, not „било кој“", "„Кој било“, а не „било кој“"),
        Message("the pronoun comes first: кој било, што било", "заменката стои прва: кој било, што било"),
        _any,
    ),
    warning(
        r"(?<=[\d}#] )(?:денови|часови)\b",
        Message("„дена“ and „часа“ after a number", "„Дена“ и „часа“ по број"),
        Message("after a number: дена, часа", "по број: дена, часа"),
        _counted_plural,
    ),
    warning(
        r"\b(?-i:[A-Z]{2,5})-(?:от|та|то|ите)\b",
        Message("Article on an abbreviation", "Член додаден на кратенка"),
        Message(
            "put the article on a noun: PIN-кодот, URL-адресата",
            "членот се додава на именка: PIN-кодот, URL-адресата",
        ),
        _article_on_a_noun,
    ),
    warning(
        rf"\b(?-i:{_ABBREVIATIONS}) (?:{_NOUNS_AFTER_AN_ABBREVIATION})\b",
        Message("Abbreviation without a hyphen", "Кратенка без цртичка"),
        Message("a hyphen after the abbreviation: PIN-код", "по кратенката се пишува цртичка: PIN-код"),
        _with_hyphen,
    ),
    warning(
        r"\b(?:ве )?молиме\b",
        Message("„Ве молиме“ is not needed", "„Ве молиме“ е непотребно"),
        Message('leave out "please"', "„please“ не се преведува"),
    ),
    warning(
        r"\.\.\.",
        Message("Three dots instead of „…“", "Три точки наместо знакот „…“"),
        Message("use one character: …", "трите точки се еден знак: …"),
        _ellipsis,
    ),
    warning(
        r"—",
        Message("Long dash instead of a short one", "Долга црта наместо кратка"),
        Message("Macedonian uses the short dash: –", "во македонскиот се пишува кратка црта: –"),
        _short_dash,
    ),
    warning(
        r"(?<=[а-шѓѕјљњќџ])(?:\((?:а|и|та|ти|на|ка)\)|/(?:а|и|та|ла)\b)",
        Message("Two forms in one word", "Две форми во еден збор"),
        Message(
            "do not write two forms; choose a wording without gender or number",
            "не се пишуваат две форми; подобар е текст што не зависи од род и број",
        ),
    ),
)


def is_misspelled(word: str) -> bool:
    """Whether a rule reports this word as an error."""
    return any(
        wording.rule.level is Level.ERROR and wording.pattern.fullmatch(word) for wording in WORDING_RULES
    )


def check_wording(text: str) -> Iterator[Finding]:
    """The first place in the text where each rule applies."""
    for hit in first_hits(WORDING_RULES, text):
        message = Message(f"„{hit.found}“: {hit.advice.english}", f"„{hit.found}“: {hit.advice.macedonian}")
        yield hit.rule.finding(message, hit.found, suggestion=hit.suggestion)
