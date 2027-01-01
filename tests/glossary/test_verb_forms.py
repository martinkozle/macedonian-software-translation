from collections.abc import Callable

import pytest

from glossary.model import Entry, Glossary, Verb
from glossary.verbs import all_verbs, verb_of

CLICK = Verb("кликни", "кликнете", perfective="кликне", imperfective="кликнува")


@pytest.mark.parametrize(
    ("fields", "verb"),
    [
        pytest.param(
            "{mk: додај, forms: {user_form: додајте, perfective: додаде, imperfective: додава}}",
            Verb("додај", "додајте", "додаде", "додава"),
            id="imperative from mk",
        ),
        pytest.param(
            "{mk: прекини ја врската, forms: {user_form: прекинете ја врската,"
            " perfective: ја прекине врската, imperfective: ја прекинува врската}}",
            Verb("прекини", "прекинете", "прекине", "прекинува"),
            id="phrase with a pronoun",
        ),
        pytest.param(
            "{mk: Додај, forms: {user_form: Додајте, perfective: додаде, imperfective: додава}}",
            Verb("додај", "додајте", "додаде", "додава"),
            id="capitals of a button",
        ),
        pytest.param(
            "{mk: претпочита, forms: {imperative: претпочитај, user_form: претпочитајте,"
            " imperfective: претпочита}}",
            Verb("претпочитај", "претпочитајте", "претпочита", "претпочита"),
            id="only an imperfective verb",
        ),
        pytest.param(
            "{mk: печати, forms: {user_form: печатете, perfective: испечати, imperfective: печати}}",
            Verb("печати", "печатете", "печати", "печати"),
            id="imperative of the imperfective verb",
        ),
    ],
)
def test_verb_of(make_entry: Callable[[str], Entry], fields: str, verb: Verb) -> None:
    assert verb_of(make_entry(fields)) == verb


@pytest.mark.parametrize(
    "fields",
    [
        pytest.param("", id="no forms"),
        pytest.param("{mk: додај, forms: {user_form: додајте, imperfective: додава}}", id="no perfective"),
        pytest.param(
            "{mk: вклучи/исклучи, forms: {user_form: вклучете/исклучете,"
            " perfective: вклучи/исклучи, imperfective: вклучува/исклучува}}",
            id="pair of verbs",
        ),
        pytest.param(
            "{mk: дознајте повеќе, forms: {user_form: дознајте повеќе,"
            " perfective: дознае повеќе, imperfective: дознава повеќе}}",
            id="button in the plural",
        ),
        pytest.param(
            "{pos: noun, mk: додај, forms: {user_form: додајте, perfective: додаде, imperfective: додава}}",
            id="no verb",
        ),
    ],
)
def test_entry_without_a_row(make_entry: Callable[[str], Entry], fields: str) -> None:
    assert verb_of(make_entry(fields)) is None


def test_all_verbs_are_sorted_and_have_one_row_each(make_entry: Callable[[str], Entry]) -> None:
    forms = "forms: {user_form: додајте, perfective: додаде, imperfective: додава}"
    entries = (make_entry(f"{{mk: додај, {forms}}}"), make_entry(f"{{mk: додај во албум, {forms}}}"))
    add = Verb("додај", "додајте", "додаде", "додава")
    assert all_verbs(Glossary({}, {"a.yaml": entries}, other_verbs=(CLICK, add))) == [add, CLICK]
