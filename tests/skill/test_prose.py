from __future__ import annotations

import pytest

from mktext.findings import BilingualError
from mktext.prose import Block, Kind, compare_prose, split_blocks
from mktext.translation import TextPair


@pytest.mark.parametrize(
    ("text", "blocks"),
    [
        pytest.param(
            "One\ntwo\n\nThree",
            [Block(1, Kind.PARAGRAPH, "One two"), Block(4, Kind.PARAGRAPH, "Three")],
            id="wrapped-paragraph",
        ),
        pytest.param(
            "# Title\nText",
            [Block(1, Kind.HEADING, "Title"), Block(2, Kind.PARAGRAPH, "Text")],
            id="text-right-under-a-heading",
        ),
        pytest.param(
            "Steps:\n- one\n  more\n* two\n1. three\n2) four",
            [
                Block(1, Kind.PARAGRAPH, "Steps:"),
                Block(2, Kind.LIST_ITEM, "one more"),
                Block(4, Kind.LIST_ITEM, "two"),
                Block(5, Kind.LIST_ITEM, "three"),
                Block(6, Kind.LIST_ITEM, "four"),
            ],
            id="list",
        ),
        pytest.param(
            "| a | b |\n|---|---|\n| c | d |",
            [
                Block(1, Kind.TABLE_ROW, "| a | b |"),
                Block(2, Kind.TABLE_ROW, "|---|---|"),
                Block(3, Kind.TABLE_ROW, "| c | d |"),
            ],
            id="table",
        ),
        pytest.param(
            "One\n```sh\nrun\n\nit\n```\nTwo\n~~~\ncode\n~~~",
            [Block(1, Kind.PARAGRAPH, "One"), Block(7, Kind.PARAGRAPH, "Two")],
            id="code",
        ),
        pytest.param(
            "One\r\ntwo\r\n\r\nThree",
            [Block(1, Kind.PARAGRAPH, "One two"), Block(4, Kind.PARAGRAPH, "Three")],
            id="windows-line-ends",
        ),
        pytest.param(
            "- [x] done\n> 1. quoted",
            [Block(1, Kind.LIST_ITEM, "done"), Block(2, Kind.LIST_ITEM, "quoted")],
            id="nested-marks",
        ),
        pytest.param(
            "-5 degrees\n#hashtag",
            [Block(1, Kind.PARAGRAPH, "-5 degrees #hashtag")],
            id="no-list-and-no-heading",
        ),
        pytest.param(
            "````md\n```sh\nrun\n```\n````\nAfter",
            [Block(6, Kind.PARAGRAPH, "After")],
            id="fence-inside-a-longer-one",
        ),
        pytest.param(
            "~~~\n```\n~~~\nAfter", [Block(4, Kind.PARAGRAPH, "After")], id="fence-of-the-other-sign"
        ),
        pytest.param(
            "```\n```sh\n```\nAfter", [Block(4, Kind.PARAGRAPH, "After")], id="closing-fence-has-no-name"
        ),
        pytest.param(
            "```x``` is\ncode.", [Block(1, Kind.PARAGRAPH, "```x``` is code.")], id="code-in-a-sentence"
        ),
        pytest.param(
            "> ```\n> run\n> ```\n> After", [Block(4, Kind.PARAGRAPH, "After")], id="code-in-a-quote"
        ),
        pytest.param("```\n> ```\nrun\n```\nAfter", [Block(5, Kind.PARAGRAPH, "After")], id="quote-in-code"),
        pytest.param(
            "Before\n> One\n> two\n>\n> Three",
            [
                Block(1, Kind.PARAGRAPH, "Before"),
                Block(2, Kind.PARAGRAPH, "One two"),
                Block(5, Kind.PARAGRAPH, "Three"),
            ],
            id="wrapped-quote",
        ),
        pytest.param(
            "Made in the year\n1990. It works.",
            [Block(1, Kind.PARAGRAPH, "Made in the year 1990. It works.")],
            id="number-at-the-start-of-a-wrapped-line",
        ),
        pytest.param(
            "Steps:\n1) one\n2) two",
            [
                Block(1, Kind.PARAGRAPH, "Steps:"),
                Block(2, Kind.LIST_ITEM, "one"),
                Block(3, Kind.LIST_ITEM, "two"),
            ],
            id="list-right-under-a-paragraph",
        ),
        pytest.param("3. three", [Block(1, Kind.LIST_ITEM, "three")], id="list-from-another-number"),
        pytest.param(
            "---\ntitle: x\n\nlang: mk\n---\nText", [Block(6, Kind.PARAGRAPH, "Text")], id="front-matter"
        ),
        pytest.param(
            "---\n\nText\n\n---",
            [
                Block(1, Kind.PARAGRAPH, "---"),
                Block(3, Kind.PARAGRAPH, "Text"),
                Block(5, Kind.PARAGRAPH, "---"),
            ],
            id="line-at-the-start",
        ),
        pytest.param("\n \n", [], id="empty"),
    ],
)
def test_split_blocks(text: str, blocks: list[Block]) -> None:
    assert split_blocks(text) == blocks


def test_paragraphs_with_other_line_breaks_are_paired() -> None:
    """A translator does not keep the line breaks. The line number is of the Macedonian file."""
    translation = compare_prose("# Add\n\nOpen the\nalbum.", "# Додај\n\n\nОтвори\nго\nалбумот.")
    assert translation.pairs == [
        TextPair("line 1", "Add", "Додај"),
        TextPair("line 4", "Open the album.", "Отвори го албумот."),
    ]


@pytest.mark.parametrize(
    ("english", "macedonian", "in_english", "in_macedonian"),
    [
        pytest.param(
            "# A\n\nOne\n\n- two",
            "# А\n\n- два",
            "The first difference: a paragraph (line 3) in English, a list item (line 3) in Macedonian",
            "Прва разлика: пасус (ред 3) во англиската, ставка (ред 3) во македонската",
            id="other-kind",
        ),
        pytest.param(
            "One\n\nTwo\n\nThree",
            "Едно\n\nДва",
            "The first difference: a paragraph (line 5) in English, the end of the file in Macedonian",
            "Прва разлика: пасус (ред 5) во англиската, крај во македонската",
            id="same-kinds",
        ),
    ],
)
def test_different_number_of_paragraphs(
    english: str, macedonian: str, in_english: str, in_macedonian: str
) -> None:
    with pytest.raises(BilingualError) as raised:
        compare_prose(english, macedonian)
    assert str(raised.value) == (
        "the English file has 3 headings, paragraphs, list items and table rows, the Macedonian one 2. "
        + in_english
    )
    assert raised.value.message.macedonian == (
        "Англиската датотека има 3 наслови, пасуси, ставки и редови на табели, а македонската 2. "
        + in_macedonian
    )
