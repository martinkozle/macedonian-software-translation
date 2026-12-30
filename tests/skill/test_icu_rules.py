import pytest

from mktext import icu
from mktext.findings import Finding, Level
from mktext.icu_rules import check_icu

DAYS = "{n, plural, one {# day} other {# days}}"
OWNER = "{who, select, me {my} other {their}}"


def check_texts(english: str, macedonian: str) -> list[Finding]:
    return list(check_icu(icu.parse(english), icu.parse(macedonian)))


@pytest.mark.parametrize(
    ("english", "macedonian"),
    [
        pytest.param(DAYS, "{n, plural, one {# ден} other {# дена}}", id="plural"),
        pytest.param(DAYS, "{n, plural, one {{n} ден} other {{n} дена}}", id="number-by-its-name"),
        pytest.param(DAYS, "{n, plural, =1 {еден ден} one {# ден} other {# дена}}", id="exact-number"),
        pytest.param(DAYS, "{n, plural, one {ден} other {дена}}", id="no-number-in-any-form"),
        pytest.param("{n, plural, other {#}}", "{n, plural, other {#}}", id="no-one-in-the-english"),
        pytest.param(OWNER, "{who, select, other {нивни}}", id="select-with-fewer-branches"),
        pytest.param(
            "{n, selectordinal, other {#th}}",
            "{n, selectordinal, one {#-ви} two {#-ри} many {#-ми} other {#-ти}}",
            id="ordinal",
        ),
    ],
)
def test_good_message(english: str, macedonian: str) -> None:
    assert check_texts(english, macedonian) == []


@pytest.mark.parametrize(
    ("english", "macedonian", "level", "message"),
    [
        pytest.param(
            DAYS,
            "{n, plural, one {1 ден} other {# дена}}",
            Level.ERROR,
            '"one" of {n} also covers 21, 31 and 101: write # there, and put a text without a number in =1',
            id="one-without-the-number",
        ),
        pytest.param(
            DAYS,
            "{n, plural, one {# ден} few {# дена} other {# дена}}",
            Level.ERROR,
            '"few" does not exist in Macedonian; use one, other or =N',
            id="form-of-another-language",
        ),
        pytest.param(
            "{n, selectordinal, other {#th}}",
            "{n, selectordinal, few {#-ти} other {#-ти}}",
            Level.ERROR,
            '"few" does not exist in Macedonian; use many, one, other, two or =N',
            id="ordinal-form-of-another-language",
        ),
        pytest.param(
            DAYS, "{n, plural, one {# ден}}", Level.ERROR, '{n, plural} has no "other" branch', id="no-other"
        ),
        pytest.param(
            DAYS,
            "{n, plural, other {# дена}}",
            Level.WARNING,
            '{n, plural} has no "one" branch, which 1, 21, 31 and 101 need',
            id="no-one",
        ),
        pytest.param(
            OWNER,
            "{who, select, he {негов} other {нивни}}",
            Level.ERROR,
            '{who, select} has a branch "he" that the English does not have',
            id="unknown-branch",
        ),
        pytest.param(f"{DAYS} {{x}}", DAYS, Level.ERROR, "{x} is missing", id="missing-argument"),
        pytest.param(DAYS, f"{DAYS} {{x}}", Level.ERROR, "{x} is not in the English", id="extra-argument"),
    ],
)
def test_wrong_message(english: str, macedonian: str, level: Level, message: str) -> None:
    findings = check_texts(english, macedonian)
    assert [(finding.level, finding.message.english) for finding in findings] == [(level, message)]
