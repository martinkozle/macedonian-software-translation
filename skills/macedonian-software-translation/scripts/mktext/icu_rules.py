"""Compare the structure of two ICU messages."""

from __future__ import annotations

from collections.abc import Iterator

from mktext import catalog
from mktext.findings import Finding, Message
from mktext.icu import Argument, IcuMessage, Number, Selection, SelectionKind, walk
from mktext.plurals import ORDINAL_FORMS, PLURAL_FORMS


def check_icu(english: IcuMessage, macedonian: IcuMessage) -> Iterator[Finding]:
    yield from _check_arguments(english, macedonian)
    english_selections = _selections(english)
    for selection in _selections(macedonian):
        if "other" not in selection.branches:
            start = f"{{{selection.name}, {selection.kind.value}}}"
            message = Message(f'{start} has no "other" branch', f"{start} нема гранка „other“")
            yield catalog.NO_FORM_OTHER.finding(message, missing="other")
        if selection.kind is SelectionKind.SELECT:
            yield from _check_select(selection, english_selections)
        else:
            yield from _check_forms(selection)
        if selection.kind is SelectionKind.PLURAL:
            yield from _check_one(selection, english_selections)


def _selections(message: IcuMessage) -> list[Selection]:
    return [node for node in walk(message) if isinstance(node, Selection)]


def _argument_names(message: IcuMessage) -> set[str]:
    return {node.name for node in walk(message) if isinstance(node, (Argument, Selection))}


def _check_arguments(english: IcuMessage, macedonian: IcuMessage) -> Iterator[Finding]:
    english_names, macedonian_names = _argument_names(english), _argument_names(macedonian)
    for name in sorted(english_names - macedonian_names):
        argument = f"{{{name}}}"
        message = Message(f"{argument} is missing", f"Недостасува {argument}")
        yield catalog.MISSING_PLACEHOLDER.finding(message, missing=argument)
    for name in sorted(macedonian_names - english_names):
        argument = f"{{{name}}}"
        message = Message(f"{argument} is not in the English", f"Во англискиот текст нема {argument}")
        yield catalog.EXTRA_PLACEHOLDER.finding(message, argument)


def _check_select(selection: Selection, english_selections: list[Selection]) -> Iterator[Finding]:
    """The branches of a select are values in the program, so the translation cannot add one."""
    english_branches = {
        english.name: set(english.branches)
        for english in english_selections
        if english.kind is SelectionKind.SELECT
    }
    if selection.name not in english_branches:
        return
    start = f"{{{selection.name}, select}}"
    for branch in sorted(set(selection.branches) - english_branches[selection.name] - {"other"}):
        message = Message(
            f'{start} has a branch "{branch}" that the English does not have',
            f"{start} има гранка „{branch}“ што ја нема во англискиот текст",
        )
        yield catalog.UNKNOWN_BRANCH.finding(message, branch)


def _check_forms(selection: Selection) -> Iterator[Finding]:
    forms = PLURAL_FORMS if selection.kind is SelectionKind.PLURAL else ORDINAL_FORMS
    names = ", ".join(sorted(forms))
    for branch in selection.branches:
        if branch not in forms and not branch.startswith("="):
            message = Message(
                f'"{branch}" does not exist in Macedonian; use {names} or =N',
                f"„{branch}“ не постои во македонскиот; може {names} или =N",
            )
            yield catalog.UNKNOWN_FORM.finding(message, branch)


def _check_one(plural: Selection, english_selections: list[Selection]) -> Iterator[Finding]:
    """The form "one" is for 1, 21, 31 and 101, so it has to show the number."""
    name = plural.name
    one, other = plural.branches.get("one"), plural.branches.get("other", ())
    if one is None:
        if any(
            english.kind is SelectionKind.PLURAL and english.name == name and "one" in english.branches
            for english in english_selections
        ):
            message = Message(
                f'{{{name}, plural}} has no "one" branch, which 1, 21, 31 and 101 need',
                f"{{{name}, plural}} нема гранка „one“, а таа е потребна за 1, 21, 31 и 101",
            )
            yield catalog.NO_FORM_ONE.finding(message, missing="one")
    elif _shows_number(other, name) and not _shows_number(one, name):
        message = Message(
            f'"one" of {{{name}}} also covers 21, 31 and 101: '
            "write # there, and put a text without a number in =1",
            f"„one“ за {{{name}}} важи и за 21, 31 и 101: таму треба #, а текстот без број оди во =1",
        )
        yield catalog.ONE_WITHOUT_NUMBER.finding(message, "one")


def _shows_number(branch: IcuMessage, name: str) -> bool:
    return any(
        isinstance(node, Number) or (isinstance(node, Argument) and node.name == name)
        for node in walk(branch)
    )
