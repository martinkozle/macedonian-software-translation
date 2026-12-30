"""Compare the structure of two ICU messages."""

from __future__ import annotations

from collections.abc import Iterator

from mktext.findings import Finding, Level
from mktext.icu import Argument, Message, Number, Selection, SelectionKind, walk
from mktext.plurals import ORDINAL_FORMS, PLURAL_FORMS


def check_icu(english: Message, macedonian: Message) -> Iterator[Finding]:
    yield from _check_arguments(english, macedonian)
    english_selections = _selections(english)
    for selection in _selections(macedonian):
        if "other" not in selection.branches:
            message = f'{{{selection.name}, {selection.kind.value}}} has no "other" branch'
            yield Finding(Level.ERROR, message)
        if selection.kind is SelectionKind.SELECT:
            yield from _check_select(selection, english_selections)
        else:
            yield from _check_forms(selection)
        if selection.kind is SelectionKind.PLURAL:
            yield from _check_one(selection, english_selections)


def _selections(message: Message) -> list[Selection]:
    return [node for node in walk(message) if isinstance(node, Selection)]


def _argument_names(message: Message) -> set[str]:
    return {node.name for node in walk(message) if isinstance(node, (Argument, Selection))}


def _check_arguments(english: Message, macedonian: Message) -> Iterator[Finding]:
    english_names, macedonian_names = _argument_names(english), _argument_names(macedonian)
    for name in sorted(english_names - macedonian_names):
        yield Finding(Level.ERROR, f"{{{name}}} is missing")
    for name in sorted(macedonian_names - english_names):
        yield Finding(Level.ERROR, f"{{{name}}} is not in the English")


def _check_select(selection: Selection, english_selections: list[Selection]) -> Iterator[Finding]:
    """The branches of a select are values in the program, so the translation cannot add one."""
    english_branches = {
        english.name: set(english.branches)
        for english in english_selections
        if english.kind is SelectionKind.SELECT
    }
    if selection.name not in english_branches:
        return
    for branch in sorted(set(selection.branches) - english_branches[selection.name] - {"other"}):
        message = f'{{{selection.name}, select}} has a branch "{branch}" that the English does not have'
        yield Finding(Level.ERROR, message)


def _check_forms(selection: Selection) -> Iterator[Finding]:
    forms = PLURAL_FORMS if selection.kind is SelectionKind.PLURAL else ORDINAL_FORMS
    for branch in selection.branches:
        if branch not in forms and not branch.startswith("="):
            message = f'"{branch}" does not exist in Macedonian; use {", ".join(sorted(forms))} or =N'
            yield Finding(Level.ERROR, message)


def _check_one(plural: Selection, english_selections: list[Selection]) -> Iterator[Finding]:
    """The form "one" is for 1, 21, 31 and 101, so it has to show the number."""
    name = plural.name
    one, other = plural.branches.get("one"), plural.branches.get("other", ())
    if one is None:
        if any(
            english.kind is SelectionKind.PLURAL and english.name == name and "one" in english.branches
            for english in english_selections
        ):
            message = f'{{{name}, plural}} has no "one" branch, which 1, 21, 31 and 101 need'
            yield Finding(Level.WARNING, message)
    elif _shows_number(other, name) and not _shows_number(one, name):
        message = (
            f'"one" of {{{name}}} also covers 21, 31 and 101: '
            "write # there, and put a text without a number in =1"
        )
        yield Finding(Level.ERROR, message)


def _shows_number(branch: Message, name: str) -> bool:
    return any(
        isinstance(node, Number) or (isinstance(node, Argument) and node.name == name)
        for node in walk(branch)
    )
