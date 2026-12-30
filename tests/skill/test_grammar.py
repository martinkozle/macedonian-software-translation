from __future__ import annotations

import pytest

from mktext.findings import Level, Message
from mktext.grammar import check_grammar


@pytest.mark.parametrize(
    ("text", "found", "suggestion"),
    [
        pytest.param("Не додајте датотеки", "Не додајте", "Не додавајте", id="prohibition"),
        pytest.param(
            "Не го затворете", "Не го затворете", "Не го затворајте", id="prohibition-with-a-pronoun"
        ),
        pytest.param("Не испечатете", "Не испечатете", "Не печатете", id="imperfective-in-и"),
        pytest.param("Не скријте", "Не скријте", "Не кријте", id="imperfective-with-a-vowel-before-е"),
        pytest.param("Можете да додајте албум", "да додајте", "да додадете", id="imperative-after-да"),
        pytest.param("Ќе го затворете", "Ќе го затворете", "Ќе го затворите", id="imperative-after-ќе"),
        pytest.param("Потоа преземите", "преземите", "преземете", id="form-that-does-not-exist"),
        pytest.param("ПРИКАЖИТЕ", "ПРИКАЖИТЕ", "ПРИКАЖЕТЕ", id="all-in-capitals"),
        pytest.param(
            "Не им ја дозволете", "Не им ја дозволете", "Не им ја дозволувајте", id="other-pronouns"
        ),
        pytest.param("А најдобро: нај брзо", "нај брзо", "најбрзо", id="superlative"),
    ],
)
def test_error(text: str, found: str, suggestion: str) -> None:
    assert findings_in(text) == [(Level.ERROR, found, suggestion)]


@pytest.mark.parametrize(
    ("text", "found", "suggestion"),
    [
        pytest.param("Отворите го албумот", "Отворите го", "Отворете го", id="statement-as-a-command"),
        pytest.param("Избриши албумот", "Избриши албумот", "Избриши го албумот", id="masculine"),
        pytest.param("Избриши сликата", "Избриши сликата", "Избриши ја сликата", id="feminine"),
        pytest.param("Избриши лозинката", "Избриши лозинката", "Избриши ја лозинката", id="feminine-in-ата"),
        pytest.param(
            "Затвори програмата", "Затвори програмата", "Затвори ја програмата", id="feminine-in-мата"
        ),
        pytest.param("Промени јавноста", "Промени јавноста", "Промени ја јавноста", id="feminine-in-оста"),
        pytest.param("Промени името", "Промени името", "Промени го името", id="neuter"),
        pytest.param("Избришете датотеките", "Избришете датотеките", "Избришете ги датотеките", id="plural"),
        pytest.param(
            "Исклучи известувањата", "Исклучи известувањата", "Исклучи ги известувањата", id="plural-in-та"
        ),
        pytest.param("Избриши писмата", "Избриши писмата", "Избриши ги писмата", id="plural-of-писмо"),
        pytest.param("Избриши местата", "Избриши местата", "Избриши ги местата", id="plural-of-место"),
        pytest.param("Поврзи децата", "Поврзи децата", "Поврзи ги децата", id="plural-of-дете"),
        pytest.param("Избриши видеата", "Избриши видеата", "Избриши ги видеата", id="plural-of-видео"),
        pytest.param("Уреди складиштата", "Уреди складиштата", "Уреди ги складиштата", id="plural-in-иштата"),
        pytest.param(
            "Уреди дејствијата", "Уреди дејствијата", "Уреди ги дејствијата", id="plural-in-ствијата"
        ),
        pytest.param("Скриј менијата", "Скриј менијата", "Скриј ги менијата", id="plural-in-ијата"),
        pytest.param("Избриши двата албума", "Избриши двата", "Избриши ги двата", id="both"),
        pytest.param("Избери опцијата", "Избери опцијата", "Избери ја опцијата", id="feminine-in-цијата"),
        pytest.param("Избриши линијата", "Избриши линијата", "", id="feminine-or-plural-in-ијата"),
        pytest.param("Затвори табот", "Затвори табот", "Затвори го табот", id="article-in-бот"),
        pytest.param("**Избриши албумот.**", "Избриши албумот", "Избриши го албумот", id="bold"),
        pytest.param("Допрете „Избриши албумот“", "Избриши албумот", "Избриши го албумот", id="in-quotes"),
        pytest.param("(Избриши албумот)", "Избриши албумот", "Избриши го албумот", id="in-brackets"),
        pytest.param("| Избриши албумот |", "Избриши албумот", "Избриши го албумот", id="in-a-table"),
        pytest.param(
            "Крај! Избриши албумот", "Избриши албумот", "Избриши го албумот", id="after-an-exclamation"
        ),
        pytest.param("Крај\nИзбриши албумот", "Избриши албумот", "Избриши го албумот", id="second-line"),
        pytest.param("Совет: Избриши албумот", "Избриши албумот", "Избриши го албумот", id="after-a-colon"),
        pytest.param(
            "Завршете снимањето", "Завршете снимањето", "Завршете го снимањето", id="finish-in-the-plural"
        ),
        pytest.param("Внеси ја името", "Внеси ја името", "Внеси го името", id="neuter-after-ја"),
        pytest.param(
            "Готово. Избриши албумот", "Избриши албумот", "Избриши го албумот", id="second-sentence"
        ),
        pytest.param("Зачувај ја податоците", "Зачувај ја податоците", "Зачувај ги податоците", id="number"),
        pytest.param("Отвори го сликата", "Отвори го сликата", "Отвори ја сликата", id="gender"),
        pytest.param("Отвори ги албумот", "Отвори ги албумот", "Отвори го албумот", id="one-noun-after-ги"),
        pytest.param("Избришавме ги", "Избришавме ги", "Ги избришавме", id="pronoun-after-the-verb"),
        pytest.param(
            "Благодариме на сите", "Благодариме на сите", "Им благодариме на сите", id="indirect-object"
        ),
        pytest.param(
            "Благодарам на сите", "Благодарам на сите", "Им благодарам на сите", id="thanks-of-one-person"
        ),
        pytest.param(
            "Од некој кој знае", "Од некој кој", "Од некого кој", id="somebody-after-another-preposition"
        ),
        pytest.param("За секој што сака", "За секој што", "За секого што", id="everyone-after-a-preposition"),
        pytest.param("Од тука го управувате серверот", "го управувате", "", id="manage-without-со"),
    ],
)
def test_warning(text: str, found: str, suggestion: str) -> None:
    assert findings_in(text) == [(Level.WARNING, found, suggestion)]


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("Не додавајте датотеки", id="right-prohibition"),
        pytest.param("Ако не внесете име, ќе се користи бројот", id="present-tense-like-the-imperative"),
        pytest.param("Ако не ги избришете, ќе останат", id="present-tense-with-a-pronoun"),
        pytest.param("Не користете јавна мрежа", id="prohibition-with-the-only-verb"),
        pytest.param("Ако не отстранете го", id="if-not-without-a-comma"),
        pytest.param("Дали сакате да ја\nизбришете сметката?", id="pronoun-on-the-line-before"),
        pytest.param("Не отвори", id="singular-that-is-also-the-past"),
        pytest.param("Премините меѓу слајдовите се мазни", id="transitions-as-a-noun"),
        pytest.param("Уредите ги пренесуваат сигналите", id="devices-as-a-noun"),
        pytest.param("Можете да се обидете повторно", id="present-tense-after-да"),
        pytest.param("Ограничете ги прекините", id="noun-like-a-wrong-imperative"),
        pytest.param("Кога ќе отворите го чека пораката", id="statement-inside-a-sentence"),
        pytest.param("Прикажи ги луѓето", id="plural-that-ends-as-a-neuter"),
        pytest.param("Избриши ги писмата", id="plural-that-ends-as-a-feminine"),
        pytest.param("Затвори ги прозорецот и картичката", id="two-nouns-in-the-singular"),
        pytest.param("Дозволи апликациите да прикажуваат балончиња", id="noun-that-is-a-subject"),
        pytest.param("Затвори ги прозорецот, картичката", id="two-nouns-with-a-comma"),
        pytest.param("Дозволи апликацијата во заднина да ги прикажува", id="subject-with-more-words"),
        pytest.param("Овозможи апликацијата во заднина да работи", id="enable-a-subject"),
        pytest.param("Направете копчето горе да се гледа", id="make-a-subject"),
        pytest.param("Почекајте преземањето да заврши", id="wait-for-a-subject"),
        pytest.param("Почекај преземањето на албумот да заврши", id="wait-for-a-longer-subject"),
        pytest.param("Спречи екранот да се исклучи", id="prevent-a-subject"),
        pytest.param("Остави апликацијата да работи во заднина", id="leave-a-subject"),
        pytest.param("Побарајте администраторот да ви одобри пристап", id="ask-a-subject"),
        pytest.param("Постави насловите на прозорецот да се совпаѓаат", id="set-a-subject"),
        pytest.param("Вклучете екранот да свети", id="any-verb-before-a-subject"),
        pytest.param("Заврши проверката на правописот", id="finished-as-a-statement"),
        pytest.param("Додај позната личност", id="adjective-in-ата"),
        pytest.param("Поправи прекината врска", id="participle-in-ата"),
        pytest.param("Избери проста лозинка", id="adjective-in-оста"),
        pytest.param("Остави доста простор", id="adverb-in-оста"),
        pytest.param("Остави непроменето", id="participle-in-нето"),
        pytest.param("Внеси нето износ", id="net-amount"),
        pytest.param("Додај колкото сакаш", id="adverb-in-ото"),
        pytest.param("Провери следниот пат", id="next-time"),
        pytest.param("Додај чатбот", id="chatbot"),
        pytest.param("Вклучи хотспот", id="hotspot"),
        pytest.param("Вклучи автопилот", id="autopilot"),
        pytest.param("Создај снапшот", id="snapshot"),
        pytest.param("Додај имот", id="property"),
        pytest.param("Плати рата", id="instalment"),
        pytest.param("Отстрани го колегата", id="masculine-in-ата"),
        pytest.param("Постави го фото", id="indefinite-noun-after-го"),
        pytest.param("Додај ја сите", id="no-noun-after-ја"),
        pytest.param("Избери ги фото", id="indefinite-noun-after-ги"),
        pytest.param("Фотографирај место", id="indefinite-noun-like-a-definite-one"),
        pytest.param("Откажете претплата", id="indefinite-feminine-noun"),
        pytest.param("Избриши албум", id="indefinite-object"),
        pytest.param("Ажурирај метадата", id="indefinite-noun-that-ends-as-a-definite-one"),
        pytest.param("Фотографијата избриши ја", id="pronoun-after-the-noun"),
        pytest.param("Ги избришавме", id="pronoun-before-the-verb"),
        pytest.param("Им благодариме на сите", id="both-pronoun-and-object"),
        pytest.param("Ви благодариме на сите за помошта", id="thanks-to-the-reader"),
        pytest.param("Направивме се што можевме", id="everything-without-its-accent"),
        pytest.param("Секој што сака", id="everyone-as-a-subject"),
        pytest.param("Го управувачот го нема", id="noun-from-the-verb-manage"),
        pytest.param("Отвори го управувањето", id="another-noun-from-the-verb-manage"),
        pytest.param("Отстрани ја управуваната средина", id="participle-of-the-verb-manage"),
        pytest.param("Управувајте со уредот", id="manage-with-со"),
        pytest.param("Најдобро", id="superlative-as-one-word"),
    ],
)
def test_correct_text(text: str) -> None:
    assert findings_in(text) == []


def test_message_has_the_correction_in_both_languages() -> None:
    """The command line prints only the message."""
    (finding,) = check_grammar("Можете да додајте")
    assert finding.message == Message(
        "„да додајте“: not the imperative here: да додадете",
        "„да додајте“: тука не оди заповеден начин: да додадете",
    )


def test_message_without_a_correction() -> None:
    (finding,) = check_grammar("Го управува уредот")
    assert finding.message.english == "„Го управува“: the verb takes „со“: управува со уредот"


def findings_in(text: str) -> list[tuple[Level, str, str]]:
    return [(finding.level, finding.fragment, finding.suggestion) for finding in check_grammar(text)]
