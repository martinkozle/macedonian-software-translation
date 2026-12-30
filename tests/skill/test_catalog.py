from collections import Counter

import pytest

from mktext import catalog
from mktext.findings import Message, Rule
from mktext.grammar import grammar_rules
from mktext.wording import WORDING_RULES

TITLES = [value.title for value in vars(catalog).values() if isinstance(value, Rule)] + [
    pattern_rule.rule.title for pattern_rule in (*WORDING_RULES, *grammar_rules())
]


@pytest.mark.parametrize("title", TITLES, ids=[title.english for title in TITLES])
def test_title_is_short(title: Message) -> None:
    assert 0 < len(title.english) <= 45
    assert 0 < len(title.macedonian) <= 45


def test_titles_are_different() -> None:
    """The web page puts findings with the same title in one group."""
    english = Counter(title.english for title in TITLES)
    macedonian = Counter(title.macedonian for title in TITLES)
    assert [title for title, count in (english + macedonian).items() if count > 1] == []
