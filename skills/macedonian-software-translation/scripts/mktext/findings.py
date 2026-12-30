"""What the checks report."""

from dataclasses import dataclass
from enum import Enum


class Level(Enum):
    ERROR = "error"
    WARNING = "warning"
    TERM = "term"


@dataclass(frozen=True)
class Finding:
    level: Level
    message: str


@dataclass(frozen=True)
class LocatedFinding:
    """A finding and the key of the text that it is about."""

    key: str
    finding: Finding
