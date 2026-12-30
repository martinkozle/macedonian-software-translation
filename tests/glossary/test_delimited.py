from collections.abc import Callable

import pytest

from glossary.exports.delimited import glotpress_csv, skill_tsv, weblate_csv
from glossary.model import Entry


def test_weblate_csv(make_entry: Callable[[str], Entry]) -> None:
    assert weblate_csv([make_entry("reason: Short, usual.")]) == (
        "source,target,context,translator_comments,developer_comments\n"
        'save,зачувај,save,"Short, usual. Status: proposed.",To keep a file.\n'
    )


@pytest.mark.parametrize(
    ("part_of_speech", "expected"),
    [("verb", "verb"), ("phrase", "expression"), ("abbreviation", "noun"), ("proper noun", "noun")],
)
def test_glotpress_csv(make_entry: Callable[[str], Entry], part_of_speech: str, expected: str) -> None:
    assert glotpress_csv([make_entry(f"pos: {part_of_speech}")]) == (
        f"en,mk,pos,description\nsave,зачувај,{expected},To keep a file. The usual word. Status: proposed.\n"
    )


def test_skill_tsv_gives_the_sense_only_for_a_word_with_several_rows(
    make_entry: Callable[[str], Entry],
) -> None:
    entries = [
        make_entry("context: On buttons"),
        make_entry("{id: save.noun, en: Save, pos: noun, mk: запис, definition: A saved state.}"),
        make_entry("{id: open, en: open, mk: отвори}"),
    ]
    assert skill_tsv(entries) == (
        "en\tpos\tmk\tnever\tsense\tnote\n"
        "save\tverb\tзачувај\t\tTo keep a file.\tOn buttons\n"
        "Save\tnoun\tзапис\t\tA saved state.\t\n"
        "open\tverb\tотвори\t\t\t\n"
    )


def test_skill_tsv_lists_errors_first_and_leaves_out_mixed_scripts(
    make_entry: Callable[[str], Entry],
) -> None:
    entry = make_entry(
        """
        rejected:
          - {term: сними, level: avoid, why: x}
          - {term: сејв, level: error, why: x}
          - {term: зачувaј, level: error, why: the а is Latin}
        """
    )
    assert skill_tsv([entry]).splitlines()[1] == "save\tverb\tзачувај\tсејв; сними\t\t"
