"""The problems that the checks report."""

from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Problem:
    severity: Severity
    text: str


@dataclass(frozen=True)
class Finding:
    """A problem and its place: the file, and in it the id of an entry or source."""

    file: str
    where: str
    problem: Problem


def error(text: str) -> Problem:
    return Problem(Severity.ERROR, text)


def warning(text: str) -> Problem:
    return Problem(Severity.WARNING, text)


def in_whole_file(file: str, text: str) -> Finding:
    """An error that belongs to no single entry."""
    return Finding(file, "-", error(text))


def count(findings: list[Finding], severity: Severity) -> int:
    return sum(finding.problem.severity is severity for finding in findings)
