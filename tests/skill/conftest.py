"""Shared by the tests of the skill."""

import pytest

from mktext import glossary


@pytest.fixture(scope="session")
def terms() -> tuple[glossary.Term, ...]:
    """The glossary that comes with the skill."""
    return glossary.load()
