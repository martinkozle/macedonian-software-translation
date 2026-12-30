import pytest

from mktext.letters import has_clean_words, in_one_alphabet, with_capitals_of


@pytest.mark.parametrize(
    ("word", "meant"),
    [
        pytest.param("Aлбуми", "Албуми", id="first-letter"),
        pytest.param("непознатo", "непознато", id="last-letter"),
        pytest.param("сè", "сѐ", id="accent"),
        pytest.param("Haoѓa", "Наоѓа", id="mostly-latin"),
        pytest.param("CTOП", "СТОП", id="all-in-capitals"),
        pytest.param("Dосker", "Docker", id="english-word"),
        pytest.param("cо", "со", id="short-word-that-is-also-in-the-english"),
        pytest.param("Macот", "", id="english-word-with-an-ending"),
        pytest.param("POPот", "", id="abbreviation-with-an-ending"),
        pytest.param("URLто", "", id="letters-without-a-lookalike"),
        pytest.param("Sамо", "", id="s-can-be-two-letters"),
        pytest.param("новыe", "", id="also-a-russian-letter"),
    ],
)
def test_in_one_alphabet(word: str, meant: str) -> None:
    assert in_one_alphabet(word, {"docker", "mac", "co"}) == meant


@pytest.mark.parametrize(
    ("text", "is_clean"),
    [
        pytest.param("PIN-кодот", True, id="two-words"),
        pytest.param("…", True, id="no-words"),
        pytest.param("PINкод", False, id="mixed-word"),
        pytest.param("новый", False, id="russian-letter"),
    ],
)
def test_has_clean_words(text: str, *, is_clean: bool) -> None:
    assert has_clean_words(text) is is_clean


@pytest.mark.parametrize(
    ("written", "result"),
    [
        pytest.param("неможе", "не може", id="small"),
        pytest.param("Неможе", "Не може", id="first"),
        pytest.param("НЕМОЖЕ", "НЕ МОЖЕ", id="all"),
        pytest.param("ОК", "Не може", id="short-abbreviation"),
    ],
)
def test_with_capitals_of(written: str, result: str) -> None:
    assert with_capitals_of(written, "не може") == result
