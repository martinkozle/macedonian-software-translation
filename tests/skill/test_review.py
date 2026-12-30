import dataclasses
from pathlib import Path

import pytest

from mktext.findings import Level
from mktext.review import Review, review_files, review_pairs
from mktext.translation import TextPair

STILL_HERE = TextPair("still", "Still here", "Сеуште тука")
OPEN = TextPair("open", "Open", "")


def test_review_pairs() -> None:
    review = review_pairs([STILL_HERE, OPEN])
    assert (review.checked, review.untranslated) == (1, 1)
    (located,) = review.findings
    assert (located.key, located.pair) == ("still", STILL_HERE)
    assert (located.finding.level, located.finding.fragment) == (Level.ERROR, "Сеуште")


def test_review_of_nothing() -> None:
    assert review_pairs([]) == Review(checked=0, untranslated=0, findings=[])


def test_review_files_has_the_findings_about_the_file_first(tmp_path: Path) -> None:
    path = tmp_path / "mk.po"
    path.write_text(
        'msgid ""\nmsgstr "Plural-Forms: nplurals=3; plural=0;\\n"\n\n'
        'msgid "Still here"\nmsgstr "Сеуште тука"\n\n#, fuzzy\nmsgid "Open"\nmsgstr "Отвори"\n',
        encoding="utf-8",
    )
    review = review_files([path])
    assert (review.checked, review.untranslated) == (1, 1)
    assert [(located.key, located.pair) for located in review.findings] == [
        ("header", None),
        ("Still here", dataclasses.replace(STILL_HERE, key="Still here")),
    ]


def test_unreadable_files() -> None:
    with pytest.raises(ValueError, match=r"give one \.po"):
        review_files([Path("mk.docx")])
    with pytest.raises(OSError, match=r"none\.po"):
        review_files([Path("none.po")])
