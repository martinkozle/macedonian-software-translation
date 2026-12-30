from dataclasses import replace

import pytest

from glossary.checks.sources import check_source
from glossary.findings import error
from glossary.model import Source

GOOD = Source(
    title="App",
    publisher="Team",
    url="https://app.example",
    licence="MIT",
    origin="community",
    era="mixed",
    grade="A",
    date="2019",
    corpus=(),
)


@pytest.mark.parametrize(
    ("source", "messages"),
    [
        pytest.param(GOOD, [], id="good"),
        pytest.param(replace(GOOD, era="", grade="", date=""), [], id="optional fields"),
        pytest.param(
            replace(GOOD, title="", publisher="", url="", licence="", origin=""),
            [f"'{field}' is missing" for field in ("title", "publisher", "url", "licence", "origin")],
            id="missing fields",
        ),
        pytest.param(
            replace(GOOD, origin="state"),
            ["origin 'state' is not one of community, professional, unknown"],
            id="origin",
        ),
        pytest.param(
            replace(GOOD, era="later"),
            ["era 'later' is not one of after, before, mixed, unknown"],
            id="era",
        ),
        pytest.param(replace(GOOD, grade="E"), ["grade 'E' is not one of A, B, C, D"], id="grade"),
        pytest.param(
            replace(GOOD, url="ftp://app.example"), ["url is not a web address"], id="other protocol"
        ),
        pytest.param(
            replace(GOOD, url="https://app.example/a b"), ["url is not a web address"], id="space in the url"
        ),
    ],
)
def test_check_source(source: Source, messages: list[str]) -> None:
    assert list(check_source(source)) == [error(message) for message in messages]
