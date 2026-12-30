import pytest

from glossary.text import has_word, mixed_scripts, normalized, one_line, variants


def test_one_line_joins_lines_and_keeps_capitals() -> None:
    assert one_line("  Зачувај\n  го ") == "Зачувај го"


def test_normalized_ignores_case_and_spaces() -> None:
    assert normalized("  Зачувај\n ГО ") == "зачувај го"


@pytest.mark.parametrize(
    ("term", "expected"),
    [
        pytest.param("Вклучи", {"вклучи"}, id="one term"),
        pytest.param("Вклучи/исклучи", {"вклучи/исклучи", "вклучи", "исклучи"}, id="pair"),
        pytest.param("вклучи / исклучи", {"вклучи / исклучи", "вклучи", "исклучи"}, id="pair with spaces"),
        pytest.param("и/", {"и/", "и"}, id="empty part"),
    ],
)
def test_variants(term: str, expected: set[str]) -> None:
    assert variants(term) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("Веб  сајт.", True, id="case, spaces and punctuation"),
        pytest.param("веб сајтови", False, id="longer word"),
        pytest.param("не-веб сајт", False, id="part of a compound"),
        pytest.param("сајт", False, id="only one of the words"),
    ],
)
def test_has_word(text: str, expected: bool) -> None:
    assert has_word("веб сајт", text) is expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("PIN-код за Wi-Fi 5", [], id="separate words"),
        pytest.param("Cними", ["'Cними' mixes Cyrillic with the Latin letter(s) C"], id="capital"),
        pytest.param(
            "зачyвaj",
            ["'зачyвaj' mixes Cyrillic with the Latin letter(s) a j y"],
            id="several letters in one word",
        ),
        pytest.param(
            "снимкa датотeка",
            [
                "'снимкa' mixes Cyrillic with the Latin letter(s) a",
                "'датотeка' mixes Cyrillic with the Latin letter(s) e",
            ],
            id="several words",
        ),
    ],
)
def test_mixed_scripts(text: str, expected: list[str]) -> None:
    assert list(mixed_scripts(text)) == expected
