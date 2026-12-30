"""Help with a misspelled id."""

import difflib
from collections.abc import Iterable


def did_you_mean(unknown: str, known: Iterable[str]) -> str:
    """The end of a message that names the most similar known id, or nothing if none is similar."""
    similar = difflib.get_close_matches(unknown, list(known), 1)
    return f", did you mean '{similar[0]}'?" if similar else ""
