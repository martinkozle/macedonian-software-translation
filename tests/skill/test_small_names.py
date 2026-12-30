import pytest

from mktext.small_names import is_small_name

MONTHS = "January February March April May June July August September October November December"
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday"


@pytest.mark.parametrize("name", f"{MONTHS} {DAYS} Jan Sept Tue Macedonian".split())
def test_name(name: str) -> None:
    assert is_small_name(name)


@pytest.mark.parametrize(
    ("english", "expected"),
    [
        pytest.param("Mon - Fri", True, id="two-days"),
        pytest.param("Serbian (Latin script)", True, id="brackets"),
        pytest.param("MMMM d, yyyy", True, id="format-of-a-date"),
        pytest.param("May I help?", False, id="sentence"),
        pytest.param("Week", False, id="other-word"),
    ],
)
def test_text(english: str, *, expected: bool) -> None:
    assert is_small_name(english) is expected
