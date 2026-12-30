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
        pytest.param("Избриши све", "све", Level.ERROR, id="serbian"),
        pytest.param("било што", "било што", Level.WARNING, id="any"),
        pytest.param("За 5 часови", "часови", Level.WARNING, id="after-a-number"),
        pytest.param("Работни часови", "часови", None, id="without-a-number"),
        pytest.param("Внеси го PIN-от", "PIN-от", Level.WARNING, id="article-on-an-abbreviation"),
        pytest.param("Внеси PIN код", "PIN код", Level.WARNING, id="abbreviation-without-a-hyphen"),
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
