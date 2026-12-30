from __future__ import annotations

import pytest

from mktext import catalog
from mktext.findings import Finding, Level, Message
from mktext.glossary import Term
from mktext.rules import check

DAYS = "{n, plural, one {# day} other {# days}}"


@pytest.mark.parametrize(
    ("english", "macedonian"),
    [
        pytest.param("Add album", "Додај албум", id="button"),
        pytest.param("Loading...", "Се вчитува…", id="ellipsis"),
        pytest.param("Delete {name}?", "Да се избрише „{name}“?", id="placeholder-in-quotes"),
        pytest.param("Select all", "Избери сѐ", id="accent"),
        pytest.param("%d of %d files", "%d од %d датотеки", id="printf"),
        pytest.param("100% complete", "100 % завршено", id="percent-sign"),
        pytest.param(
            "Enter the URL (from the server)",
            "Внесете ја URL-адресата (на серверот)",
            id="article-in-brackets",
        ),
        pytest.param("Open <b>Docker</b>", "Отвори го <b>Docker</b>", id="tag-and-name"),
        pytest.param(
            "{count, plural, one {# file} other {# files}} left",
            "{count, plural, one {Останува # датотека} other {Остануваат # датотеки}}",
            id="plural",
        ),
        pytest.param(
            "{n, plural, one {this file} other {these # files}}",
            "{n, plural, =1 {оваа датотека} one {# датотека} other {овие # датотеки}}",
            id="plural-with-exact-number",
        ),
        pytest.param("%s of %s", "%2$s од %1$s", id="numbered-placeholders"),
        pytest.param("%d days", "%1$d дена", id="numbered-placeholder"),
        pytest.param("%(father)s, %(mother)s", "%(father)s, %(mother)s", id="only-placeholders"),
        pytest.param("%{name}", "%{name}", id="only-a-ruby-placeholder"),
        pytest.param("%dMB free", "%d MB слободни", id="unit"),
        pytest.param("%dx%d pixels", "%d × %d пиксели", id="size"),
        pytest.param("Русский", "Русский", id="name-of-a-language"),
        pytest.param("Bulgarian (Български)", "Бугарски (Български)", id="name-of-a-language-in-brackets"),
        pytest.param("<Not Available>", "<Недостапно>", id="text-in-angle-brackets"),
        pytest.param("Enter <username>", "Внесете <корисник>", id="translated-angle-brackets"),
        pytest.param("Even safer", "Се уште побезбедно", id="even-with-a-comparative"),
        pytest.param("Email address", "Адреса за e-mail", id="e-mail"),
        pytest.param("{name} shared {name}'s album", "{name} сподели албум", id="repeated-placeholder"),
        pytest.param("Webhook URL", "URL-адреса за webhook", id="english-word-from-the-glossary"),
        pytest.param(
            "{g, select, male {his} female {her} other {their}} album",
            "{g, select, other {нивниот}} албум",
            id="select-with-fewer-branches",
        ),
        pytest.param("Log on to the server", "Најавете се на серверот", id="preposition-on"),
        pytest.param("Enable remote access", "Овозможи пристап од далечина", id="term-inside-a-longer-term"),
        pytest.param("May", "мај", id="month"),
        pytest.param("Mon", "пон", id="abbreviated-day"),
        pytest.param("English (US)", "англиски (САД)", id="language"),
        pytest.param("F j, Y", "д.м.г", id="format-of-a-date"),
        pytest.param("https://wordpress.org/support/", "https://wordpress.org/support/", id="address"),
        pytest.param("(&hellip;)", "(&hellip;)", id="html-entity"),
        pytest.param("%1$s &lsaquo; WordPress", "%1$s &lsaquo; WordPress", id="name-and-placeholder"),
        pytest.param("pdf", "pdf", id="file-type"),
        pytest.param("macOS", "macOS", id="name-with-a-small-letter"),
        pytest.param(
            "It''s {n, plural, one {#} other {#}}",
            "Тоа е {n, plural, one {#} other {#}}",
            id="apostrophe-in-icu",
        ),
    ],
)
def test_good_translation(english: str, macedonian: str, terms: tuple[Term, ...]) -> None:
    assert check(english, macedonian, terms) == []


@pytest.mark.parametrize(
    ("english", "macedonian", "message"),
    [
        pytest.param("Add", "Додади", "the imperative ends in -дај", id="imperative"),
        pytest.param("Download", "Превземи", "without „в“", id="download"),
        pytest.param("Support", "Подршка", "with two „д“", id="support"),
        pytest.param("Still here", "Сеуште тука", "write „сѐ уште“", id="still"),
        pytest.param("Unknown", "Непознатo", "mixes Latin and Cyrillic: o is U+006F", id="mixed-alphabets"),
        pytest.param("Select all", "Избери сè", "mixes Latin and Cyrillic: è is U+00E8", id="latin-accent"),
        pytest.param("Select all", "Избери се\u0300", "an accent is a separate character", id="loose-accent"),
        pytest.param("Page", "Страницы", "„ы“ in „Страницы“ is not a Macedonian letter", id="russian-letter"),
        pytest.param("Delete {name}", "Избриши", "{name} is missing", id="missing-placeholder"),
        pytest.param("Delete", "Избриши {name}", "{name} is not in the English", id="extra-placeholder"),
        pytest.param("Hi %s", "Здраво %d", "%s is missing", id="other-placeholder-type"),
        pytest.param("%s of %d", "%d од %s", "number them, as in %2$s", id="swapped-placeholders"),
        pytest.param("Hello <0>you</0>", "Здраво", "missing tags: <0>, </0>", id="missing-tags"),
        pytest.param("<b>Go</b>", "Оди", "missing tags: <b>, </b>", id="missing-html"),
        pytest.param("In a file", "Во o датотека", 'the word "o" is a Latin letter', id="latin-vowel"),
        pytest.param("Name: ", "Име:", "the spaces at the start or the end differ", id="outer-space"),
        pytest.param(
            DAYS,
            "{n, plural, one {1 ден} other {# дена}}",
            '"one" of {n} also covers 21',
            id="one-without-number",
        ),
        pytest.param(
            DAYS,
            "{n, plural, one {# ден} few {# дена} other {# дена}}",
            '"few" does not exist in Macedonian; use one, other or =N',
            id="wrong-plural-form",
        ),
        pytest.param(
            DAYS, "{n, plural, one {# ден} other {# дена}", "the ICU message is broken", id="broken-icu"
        ),
        pytest.param(DAYS, "{n, plural, one {# ден}}", 'has no "other" branch', id="no-other-branch"),
        pytest.param("Go", "<b>Оди</b>", "extra tags: <b>, </b>", id="extra-html"),
        pytest.param("<b>Go</b>", "<i>Оди", "missing tags: <b>, </b>; extra tags: <i>", id="other-html"),
        pytest.param(DAYS, "{x, plural, one {#} other {#}}", "{n} is missing", id="other-argument"),
        pytest.param(
            "{a, select, x {X} other {Y}}",
            "{a, select, z {X} other {Y}}",
            '{a, select} has a branch "z" that the English does not have',
            id="unknown-branch",
        ),
    ],
)
def test_error(english: str, macedonian: str, message: str, terms: tuple[Term, ...]) -> None:
    assert_reported(check(english, macedonian, terms), Level.ERROR, message)


@pytest.mark.parametrize(
    ("english", "macedonian", "message"),
    [
        pytest.param("Any file", "Било која датотека", "the pronoun comes first", id="any"),
        pytest.param("Delete the album", "Избриши албумот", "a definite object also needs", id="grammar"),
        pytest.param("5 days", "5 денови", "after a number: дена", id="number"),
        pytest.param("PIN", "PIN-от", "put the article on a noun", id="article"),
        pytest.param("Files", "Датотека/и", "do not write two forms", id="two-forms"),
        pytest.param('The "x" file', 'Датотеката "икс"', "the quotation marks are „ and “", id="quotes"),
        pytest.param("Really?", "Навистина", 'the English ends with "?"', id="question-mark"),
        pytest.param("It is saved", "Зачувано е.", "does not end with a full stop", id="full-stop"),
        pytest.param("Saved", "Зачувано!", "an exclamation mark that", id="exclamation-mark"),
        pytest.param("Open", "отвори", "starts with a capital letter", id="capital"),
        pytest.param("Save changes", "Save changes", "the text is still English", id="untranslated"),
        pytest.param("%s ago", "%s ago", "the text is still English", id="untranslated-with-a-placeholder"),
        pytest.param(
            "Monday morning", "понеделник наутро", "starts with a capital letter", id="day-in-a-phrase"
        ),
        pytest.param("Open the folder", "Отвори folder", "English words left: folder", id="english-word"),
        pytest.param(DAYS, "{n, plural, other {# дена}}", 'has no "one" branch', id="no-one-branch"),
    ],
)
def test_warning(english: str, macedonian: str, message: str, terms: tuple[Term, ...]) -> None:
    assert_reported(check(english, macedonian, terms), Level.WARNING, message)


def test_translation_of_broken_english_has_no_errors() -> None:
    findings = check("{n, plural, one {# day}", "{n, plural, one {# ден}")
    assert Level.ERROR not in [finding.level for finding in findings]


def test_term(terms: tuple[Term, ...]) -> None:
    assert_reported(check("Delete album", "Бриши албум", terms), Level.TERM, 'for "delete" (verb)')


def test_misspelled_word_is_reported_once(terms: tuple[Term, ...]) -> None:
    assert [finding.level for finding in check("Add album", "Додади албум", terms)] == [Level.ERROR]


def test_rejected_word_that_is_right_for_another_term() -> None:
    accept = Term("accept", "verb", "прифати", "потврди", "", "")
    confirm = Term("confirm", "verb", "потврди", "", "", "")
    assert check("Accept", "Потврди", [accept, confirm]) != []
    assert check("Accept or confirm", "Прифати или потврди", [accept, confirm]) == []


def test_the_same_finding_is_reported_once() -> None:
    message = Message('the word "o" is a Latin letter', "Зборот „o“ е латинична буква")
    assert check("Read a, b and c", "Читај o и o и o") == [
        Finding(Level.ERROR, message, catalog.LATIN_VOWEL.title, fragment="o", suggestion="о")
    ]


@pytest.mark.parametrize(
    ("english", "macedonian", "fragment"),
    [
        pytest.param("Is it still here?", "Дали сеуште е тука?", "сеуште", id="spelling"),
        pytest.param("Delete", "Избриши {name}", "{name}", id="extra-placeholder"),
        pytest.param("Delete {name}", "Избриши", "", id="missing-placeholder"),
        pytest.param("Go to page", 'Оди на <a href="x">страница</a>', '<a href="x">', id="extra-tag"),
        pytest.param("<b>Go</b> to page", "Оди на страница", "", id="missing-tag"),
        pytest.param("Unknown", "Е непознатo", "непознатo", id="mixed-alphabets"),
        pytest.param("Select all", "Избери се\u0300", "се\u0300", id="loose-accent"),
        pytest.param("In a file", "Во o датотека", "o", id="latin-vowel"),
        pytest.param("Open the folder", "Отвори folder", "folder", id="english-word"),
        pytest.param('The "x" file', 'Датотеката "икс"', '"икс"', id="quotes"),
        pytest.param("Version 4.2 is out", "Верзијата 4.2 е тука.", "тука.", id="full-stop"),
        pytest.param("Go to <b>page</b>", "Оди: <b>тука:</b>", "тука:", id="colon-before-a-tag"),
        pytest.param("Loading", "Се вчитува…", "вчитува…", id="ellipsis"),
        pytest.param("Loading…", "Се вчитува", "", id="missing-ellipsis"),
        pytest.param("Saved", "Зачувано!", "Зачувано!", id="exclamation-mark"),
        pytest.param("Open", "„отвори сега“", "отвори", id="capital"),
        pytest.param("Name ", "Име", "", id="outer-space"),
        pytest.param("Save changes", "Save changes", "Save changes", id="untranslated"),
        pytest.param('"<b>x</b>"', '"<b>икс</b>"', "", id="tag-inside-the-fragment"),
        pytest.param("Delete album", "Сега Бриши албум", "Бриши", id="term"),
        pytest.param(DAYS, "{n, plural, one {# ден} few {#} other {#}}", "few", id="plural-form"),
    ],
)
def test_fragment(english: str, macedonian: str, fragment: str, terms: tuple[Term, ...]) -> None:
    assert [finding.fragment for finding in check(english, macedonian, terms)] == [fragment]


@pytest.mark.parametrize(
    ("english", "macedonian", "suggestion"),
    [
        pytest.param("Delete {name}", "Избриши {име}", "{name}", id="translated-placeholder"),
        pytest.param("Hi %s", "Здраво %d", "%s", id="other-placeholder-type"),
        pytest.param("Delete", "Избриши {name}", "", id="extra-placeholder"),
        pytest.param("%s of %s", "%1$s од %3$s", "", id="other-notation"),
        pytest.param("Select all", "Избери се\u0300", "сѐ", id="loose-accent"),
        pytest.param("Select all", "Избери сè", "сѐ", id="latin-accent"),
        pytest.param("Albums", "Aлбуми", "Албуми", id="mixed-alphabets"),
        pytest.param("Supported", "Пoдржано", "", id="mixed-alphabets-in-a-misspelled-word"),
        pytest.param("Page", "Страницы", "", id="russian-letter"),
        pytest.param("In a file", "Во o датотека", "о", id="latin-vowel"),
        pytest.param('The "x" file', 'Датотеката "икс"', "„икс“", id="quotes"),
        pytest.param('Tag "x" and "y"', 'Ознака "x" и "y"', "", id="between-two-quotes"),
        pytest.param("The x file", "Датотеката „икс”", "“", id="closing-quote"),
        pytest.param("The x file", "Датотеката “икс”", "", id="closing-quote-of-an-english-pair"),
        pytest.param('The "<b>x</b>" file', 'Датотеката "<b>икс</b>"', "", id="tag-inside-the-fragment"),
        pytest.param("Open the folder", "отвори ја папката", "Отвори", id="capital-of-a-phrase"),
        pytest.param("Open", "отвори", "Отвори", id="capital-of-a-glossary-word"),
        pytest.param("Muharram", "мухарем", "", id="possible-name"),
        pytest.param("Your iPhone is connected", "iPhone е поврзан", "", id="name-with-a-small-letter"),
        pytest.param("It is saved", "Зачувано е.", "", id="full-stop"),
        pytest.param("Open the folder", "Отвори folder", "", id="english-word"),
        pytest.param("Delete album", "Бриши албум", "Избриши", id="term"),
    ],
)
def test_suggestion(english: str, macedonian: str, suggestion: str, terms: tuple[Term, ...]) -> None:
    suggestions = [finding.suggestion for finding in check(english, macedonian, terms) if finding.suggestion]
    assert suggestions == ([suggestion] if suggestion else [])


@pytest.mark.parametrize(
    ("english", "macedonian", "missing"),
    [
        pytest.param("Delete {name}", "Избриши", ["{name}"], id="placeholder"),
        pytest.param("{{ count }} files", "Датотеки", ["{{ count }}"], id="placeholder-as-written"),
        pytest.param("%s of %d", "%d од %s", ["", "", "", ""], id="swapped-placeholders"),
        pytest.param("<b>Go</b> to page", "Оди на страница", ["<b>"], id="first-of-two-tags"),
        pytest.param('Go to <a href="x">page</a>', "Оди на страница", ['<a href="x">'], id="tag-as-written"),
        pytest.param("Go to page", "Оди на <b>страница</b>", [""], id="extra-tag"),
        pytest.param("Really?", "Навистина", ["?"], id="question-mark"),
        pytest.param("Loading…", "Се вчитува", ["…"], id="ellipsis"),
        pytest.param("Loading...", "Се вчитува", ["..."], id="three-dots"),
        pytest.param("It is saved.", "Зачувано е", ["."], id="full-stop"),
        pytest.param("Saved", "Зачувано!", [""], id="extra-exclamation-mark"),
        pytest.param(f"{DAYS} {{x}}", "{n, plural, one {#} other {#}}", ["{x}"], id="icu-argument"),
        pytest.param("{n, number} days", "{x, number} дена", ["", ""], id="icu-argument-with-a-format"),
        pytest.param(DAYS, "{n, plural, other {# дена}}", ["one"], id="plural-form"),
    ],
)
def test_missing(english: str, macedonian: str, missing: list[str]) -> None:
    assert [finding.missing for finding in check(english, macedonian)] == missing


@pytest.mark.parametrize(
    ("english", "macedonian", "titles"),
    [
        pytest.param("Hi {name}", "Здраво", [catalog.MISSING_PLACEHOLDER.title], id="missing"),
        pytest.param("Hi", "Здраво {name}", [catalog.EXTRA_PLACEHOLDER.title], id="extra"),
        pytest.param("%s of %d", "%d од %s", [catalog.PLACEHOLDER_ORDER.title] * 4, id="swapped"),
        pytest.param(
            "%s of %d",
            "%d",
            [
                catalog.MISSING_PLACEHOLDER.title,
                catalog.PLACEHOLDER_ORDER.title,
                catalog.PLACEHOLDER_ORDER.title,
            ],
            id="one-missing-and-the-other-moved",
        ),
        pytest.param("Name", "Име:", [catalog.EXTRA_END_SIGN.title], id="extra-sign"),
        pytest.param("Name:", "Име", [catalog.MISSING_END_SIGN.title], id="missing-sign"),
    ],
)
def test_rule(english: str, macedonian: str, titles: list[Message]) -> None:
    assert [finding.rule for finding in check(english, macedonian)] == titles


def test_rule_of_a_term_names_both_words(terms: tuple[Term, ...]) -> None:
    titles = [finding.rule for finding in check("Open the files", "Отвори ги Фајл", terms)]
    assert titles == [Message("фајл → датотека", "фајл → датотека")]


@pytest.mark.parametrize(
    ("macedonian", "message"),
    [
        pytest.param("Оди", "Недостасуваат <b>, </b>", id="missing"),
        pytest.param("<b>Оди", "Недостасува </b>", id="one-missing"),
        pytest.param("<b>Оди</b><i>", "Вишок: <i>", id="extra"),
        pytest.param("<i>Оди", "Недостасуваат <b>, </b>; вишок: <i>", id="both"),
    ],
)
def test_macedonian_message_about_tags(macedonian: str, message: str) -> None:
    assert [finding.message.macedonian for finding in check("<b>Go</b>", macedonian)] == [message]


def test_macedonian_message(terms: tuple[Term, ...]) -> None:
    messages = [finding.message.macedonian for finding in check("Delete {name}?", "Бриши?", terms)]
    assert messages == [
        "Недостасува {name}",
        "„бриши“ за „delete“ (глагол): во поимникот е „избриши“",
    ]


def test_every_part_of_speech_has_a_name(terms: tuple[Term, ...]) -> None:
    for term in terms:
        check(term.english, term.never.replace(";", " "), [term])


def assert_reported(findings: list[Finding], level: Level, message: str) -> None:
    assert any(finding.level is level and message in finding.message.english for finding in findings), (
        findings
    )
