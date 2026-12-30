from __future__ import annotations

import pytest

from mktext.glossary import Term
from mktext.rules import check


@pytest.mark.parametrize(
    ("english", "macedonian", "suggestion"),
    [
        pytest.param("File", "Фајл", "Датотека", id="whole-text"),
        pytest.param("Encoding:", "Енкодирање:", "Кодирање", id="whole-text-with-a-colon"),
        pytest.param("next", "напред", "следно", id="whole-text-without-a-capital"),
        pytest.param("about ", "околу ", "", id="piece-of-a-sentence"),
        pytest.param("New file", "Нов фајл", "", id="noun-with-another-gender"),
        pytest.param("Object type", "Вид на објект", "Тип", id="noun-with-the-same-gender"),
        pytest.param("Object types", "Видови на објекти", None, id="inflected-noun-is-not-found"),
        pytest.param("General settings", "Општи поставувања", "поставки", id="plural-noun"),
        pytest.param("New post", "Нов пост", "", id="masculine-noun-in-ost"),
        pytest.param("No security", "Нема сигурност", "безбедност", id="feminine-noun-in-nost"),
        pytest.param("Unknown email", "Непозната електронска пошта", "е-пошта", id="noun-with-an-adjective"),
        pytest.param("The CPU of the processor", "Тип на ЦПУ", "", id="abbreviation-in-a-sentence"),
        pytest.param("The URL is required", "УРЛ-то е задолжително", "", id="noun-with-an-article"),
        pytest.param("Enter the PIN code", "Внеси го PIN-от", "", id="definite-form"),
        pytest.param("The last page is new", "Другата страна е нова", "", id="noun-with-another-sense"),
        pytest.param("Query", "Барање", "", id="two-choices-in-the-glossary"),
        pytest.param("Invalid key", "Невалиден клуч", "Неважечки", id="masculine-adjective"),
        pytest.param("The key is required", "Потребно е клуч", "", id="neuter-adjective"),
        pytest.param("Save the changes", "Сними ги промените", "Зачувај", id="command"),
        pytest.param("Ready to save", "Може да се сними", "", id="not-a-command"),
        pytest.param("Submit for review", "Испрати за преглед", "", id="command-with-a-preposition"),
        pytest.param("Manage images", "Менаџирај ги сликите", "", id="command-with-another-object"),
        pytest.param("Pause the video", "Пауза на видеото", "", id="noun-for-a-verb"),
        pytest.param("Pause", "Пауза", "Паузирај", id="noun-on-a-button"),
    ],
)
def test_suggestion(english: str, macedonian: str, suggestion: str | None, terms: tuple[Term, ...]) -> None:
    suggestions = {
        finding.suggestion for finding in check(english, macedonian, terms) if "→" in finding.rule.english
    }
    assert suggestions == (set() if suggestion is None else {suggestion})
