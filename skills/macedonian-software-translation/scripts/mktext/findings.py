"""What the checks report."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Level(Enum):
    ERROR = "error"
    WARNING = "warning"
    TERM = "term"


@dataclass(frozen=True)
class Message:
    """One message in both languages. The command line prints the English, the web page can show either."""

    english: str
    macedonian: str


@dataclass(frozen=True)
class Finding:
    level: Level
    message: Message
    rule: Message
    """The short title of the rule, the same for all its findings. The web page groups them by it."""
    fragment: str = ""
    """The wrong piece of the Macedonian text, exactly as it is there; empty if something is missing."""
    suggestion: str = ""
    """What to write in place of the fragment; empty if that is not certain."""
    missing: str = ""
    """What the translation lacks, exactly as in the English. If it lacks several things, the first one."""


@dataclass(frozen=True)
class Rule:
    """What all findings of one rule have in common."""

    level: Level
    title: Message

    def finding(
        self, message: Message, fragment: str = "", *, suggestion: str = "", missing: str = ""
    ) -> Finding:
        return Finding(self.level, message, self.title, fragment, suggestion, missing)


class BilingualError(ValueError):
    """A text or a file that cannot be read, with the reason in both languages; str() gives the English."""

    def __init__(self, english: str, macedonian: str) -> None:
        super().__init__(english)
        self.message = Message(english, macedonian)
