from collections.abc import Callable

import pytest

from glossary.exports.note import forms_text, translator_note
from glossary.model import Entry


def test_forms_text(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry("forms: {user_form: зачувај, invariable: true, plural: null, count: ''}")
    assert forms_text(entry) == "user form: зачувај, invariable"


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        pytest.param("", "The usual word. Status: proposed.", id="only a reason"),
        pytest.param(
            """
            reason: |
              Two
              lines
            context: Really?
            forms: {gender: m}
            rejected: [{term: сними, level: avoid, why: Old}, {term: сејв, level: error, why: English!}]
            """,
            "gender: m. Two lines. Really? Not сними: Old. Not сејв: English! Status: proposed.",
            id="all parts",
        ),
    ],
)
def test_translator_note(make_entry: Callable[[str], Entry], fields: str, expected: str) -> None:
    assert translator_note(make_entry(fields)) == expected
