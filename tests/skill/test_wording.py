from __future__ import annotations

import pytest

from mktext.findings import Level
from mktext.wording import check_wording


@pytest.mark.parametrize(
    ("text", "found", "level"),
    [
        pytest.param("Додајте албум", "Додајте", None, id="right-imperative"),
        pytest.param("Создади албум", "Создади", Level.ERROR, id="imperative"),
        pytest.param("Се превзема", "превзема", Level.ERROR, id="download"),
        pytest.param("Не е подржано", "подржано", Level.ERROR, id="support"),
        pytest.param("Неможе да се отвори", "Неможе", Level.ERROR, id="cannot"),
        pytest.param("Неуспеа", "Неуспеа", Level.ERROR, id="failed"),
        pytest.param("Сеуште се вчитува", "Сеуште", Level.ERROR, id="still-as-one-word"),
        pytest.param("Се уште се вчитува", "Се уште", Level.WARNING, id="still-without-accent"),
        pytest.param("Се уште побрзо", "Се уште", None, id="even-faster"),
        pytest.param("Земи го во предвид", "во предвид", Level.ERROR, id="into-account"),
        pytest.param("Да ли сте сигурни?", "Да ли", Level.ERROR, id="whether"),
        pytest.param("За сега нема", "За сега", Level.WARNING, id="for-now"),
        pytest.param("Нема предплата", "предплата", Level.ERROR, id="subscription"),
        pytest.param("Претходно претплати се", "претплати", None, id="right-subscription"),
        pytest.param("Видџетот е додаден", "Видџетот", Level.ERROR, id="widget"),
        pytest.param("Додај потсетник", "потсетник", None, id="right-reminder"),
        pytest.param("Избриши све", "све", Level.ERROR, id="serbian"),
        pytest.param("било што", "било што", Level.WARNING, id="any"),
        pytest.param("За 5 часови", "часови", Level.WARNING, id="after-a-number"),
        pytest.param("Работни часови", "часови", None, id="without-a-number"),
        pytest.param("Внеси го PIN-от", "PIN-от", Level.WARNING, id="article-on-an-abbreviation"),
        pytest.param("Внеси PIN код", "PIN код", Level.WARNING, id="abbreviation-without-a-hyphen"),
        pytest.param("Прати SMS порака", "SMS порака", Level.WARNING, id="abbreviation-before-a-message"),
        pytest.param("Провери дали VPN функционира", "VPN функционира", None, id="verb-like-a-noun"),
        pytest.param("Додај AI функција", "AI функција", Level.WARNING, id="abbreviation-before-a-function"),
        pytest.param("Избери AI модели", "AI модели", Level.WARNING, id="abbreviation-before-a-model"),
        pytest.param(
            "Прикажи HTML содржина", "HTML содржина", Level.WARNING, id="abbreviation-before-content"
        ),
        pytest.param("Отвори GIMP датотека", "GIMP датотека", None, id="name-in-capitals"),
        pytest.param("Отвори zip датотека", "zip датотека", None, id="abbreviation-in-small-letters"),
        pytest.param("Ве молиме почекајте", "Ве молиме", Level.WARNING, id="please"),
        pytest.param("Се вчитува...", "...", Level.WARNING, id="three-dots"),
        pytest.param("Имиџ — албум", "—", Level.WARNING, id="long-dash"),
        pytest.param("Избран(а)", "(а)", Level.WARNING, id="two-forms"),
    ],
)
def test_check_wording(text: str, found: str, level: Level | None) -> None:
    levels = [
        finding.level for finding in check_wording(text) if finding.message.english.startswith(f"„{found}“: ")
    ]
    assert levels == ([level] if level else [])


@pytest.mark.parametrize(
    ("text", "suggestion"),
    [
        pytest.param("Додади албум", "Додај", id="imperative"),
        pytest.param("Може и да создадите албум", "", id="not-an-imperative"),
        pytest.param("Кликнете и создадите албум", "создајте", id="imperative-plural"),
        pytest.param("ДОДАДИ", "ДОДАЈ", id="all-in-capitals"),
        pytest.param("Можете да ја превземете", "преземете", id="download-in-another-form"),
        pytest.param("Превземањата", "Преземањата", id="download-with-an-article"),
        pytest.param("Се подржува", "поддржува", id="support-verb"),
        pytest.param("Без подршката", "поддршката", id="support-with-an-article"),
        pytest.param("Подржка", "Поддршка", id="support-with-two-mistakes"),
        pytest.param("Подршува", "", id="support-in-an-unknown-form"),
        pytest.param("Подржувa", "", id="support-with-a-latin-letter"),
        pytest.param("Неможете да влезете", "Не можете", id="cannot"),
        pytest.param("Прикачувањето неуспеа", "не успеа", id="failed"),
        pytest.param("Сеуште се вчитува", "Сѐ уште", id="still-as-one-word"),
        pytest.param("Сеуште побрзо", "", id="even-faster"),
        pytest.param("Се уште се вчитува", "Сѐ уште", id="still-without-accent"),
        pytest.param("Земете го во предвид", "предвид", id="into-account"),
        pytest.param("Да ли сте сигурни?", "Дали", id="whether"),
        pytest.param("За сега нема", "Засега", id="for-now"),
        pytest.param("Предплатите истекоа", "Претплатите", id="subscription-with-an-article"),
        pytest.param("Додај видџети", "виџети", id="widget"),
        pytest.param("Додај подсетник", "потсетник", id="reminder"),
        pytest.param("Избриши го подсетникот", "потсетникот", id="reminder-with-an-article"),
        pytest.param("Избриши све", "", id="serbian-with-two-translations"),
        pytest.param("Подешавања", "Поставки", id="serbian"),
        pytest.param("Ново подешавање", "", id="serbian-with-another-gender"),
        pytest.param("Било која датотека", "Која било", id="any"),
        pytest.param("Ќе било кој", "", id="part-of-a-verb"),
        pytest.param("За 5 денови", "дена", id="days"),
        pytest.param("За 11 часови", "часа", id="eleven-hours"),
        pytest.param("За 21 денови", "", id="singular-after-21"),
        pytest.param("Внеси го PIN-от", "PIN-кодот", id="article"),
        pytest.param("URL-то е погрешно", "", id="article-with-another-gender"),
        pytest.param("Внеси PIN кодот", "PIN-кодот", id="hyphen"),
        pytest.param("Нема HTTPS врска", "HTTPS-врска", id="hyphen-after-a-longer-abbreviation"),
        pytest.param("Ве молиме почекајте", "", id="please"),
        pytest.param("Се вчитува...", "…", id="three-dots"),
        pytest.param("Се вчитува....", "", id="four-dots"),
        pytest.param("Имиџ — албум", "–", id="long-dash"),
        pytest.param("Имиџ—албум", "", id="long-dash-without-spaces"),
        pytest.param("Избран(а)", "", id="two-forms"),
    ],
)
def test_suggestion(text: str, suggestion: str) -> None:
    assert [finding.suggestion for finding in check_wording(text)] == [suggestion]
