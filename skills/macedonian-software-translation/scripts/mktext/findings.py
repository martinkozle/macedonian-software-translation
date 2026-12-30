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
    fragment: str = ""
    """The wrong piece of the Macedonian text, exactly as it is there; empty if something is missing."""


def error(english: str, macedonian: str, fragment: str = "") -> Finding:
    return Finding(Level.ERROR, Message(english, macedonian), fragment)


def warning(english: str, macedonian: str, fragment: str = "") -> Finding:
    return Finding(Level.WARNING, Message(english, macedonian), fragment)


class BilingualError(ValueError):
    """A text or a file that cannot be read, with the reason in both languages; str() gives the English."""

    def __init__(self, english: str, macedonian: str) -> None:
        super().__init__(english)
        self.message = Message(english, macedonian)
