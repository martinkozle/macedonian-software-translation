import pytest

from mktext.placeholders import Placeholder, placeholders, replace_placeholders, tags, visible


@pytest.mark.parametrize(
    ("text", "written"),
    [
        pytest.param("%s of %d", ["%s", "%d"], id="printf"),
        pytest.param("%.2f %5d %lu", ["%.2f", "%5d", "%lu"], id="printf-with-width"),
        pytest.param("%dMB free", ["%d"], id="printf-before-a-unit"),
        pytest.param("%dx%d pixels", ["%d", "%d"], id="printf-around-a-letter"),
        pytest.param("%(name)s", ["%(name)s"], id="python"),
        pytest.param("%{name} {b} %{}", ["{b}", "{}", "%{name}"], id="ruby"),
        pytest.param("{{ count }} ${x} {0} {}", ["{{ count }}", "${x}", "{0}", "{}"], id="braces"),
        pytest.param("%count% of %max.size%", ["%count%", "%max.size%"], id="symfony"),
        pytest.param("%sdocumentation%s", ["%s", "%s"], id="printf-around-a-word"),
        pytest.param("%#@days@ left", ["%#@days@"], id="stringsdict"),
        pytest.param("100% complete", [], id="percent-sign"),
        pytest.param("50%% done", [], id="escaped-percent-sign"),
        pytest.param("50% discount", [], id="percent-sign-before-d"),
    ],
)
def test_placeholders_as_written(text: str, written: list[str]) -> None:
    assert list(placeholders(text).values()) == written


@pytest.mark.parametrize(
    ("one", "other"),
    [
        pytest.param("%s of %s", "%2$s од %1$s", id="numbered"),
        pytest.param("%i", "%d", id="integer-types"),
        pytest.param("{{count}}", "{{ count }}", id="spaces-in-braces"),
    ],
)
def test_equal_placeholders(one: str, other: str) -> None:
    assert set(placeholders(one)) == set(placeholders(other))


def test_only_printf_without_a_name_is_numbered() -> None:
    assert [placeholder.is_numbered for placeholder in placeholders("{0} %s %(name)s")] == [
        False,
        True,
        False,
    ]


def test_placeholders_are_sorted_by_place() -> None:
    assert sorted(placeholders("{a} %2$s %1$d")) == [
        Placeholder("%", "1", "d"),
        Placeholder("%", "2", "s"),
        Placeholder("{", "{a}"),
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param('<b>Go</b> <a href="x">there</a>', {"<b", "</b", "<a", "</a"}, id="html"),
        pytest.param("<0>you</0>", {"<0", "</0"}, id="numbered"),
        pytest.param("<link>x</link>", {"<link", "</link"}, id="own-tag"),
        pytest.param("<xliff:g>x</xliff:g>", {"<xliff:g", "</xliff:g"}, id="tag-with-a-prefix"),
        pytest.param("<Icon/>", {"<Icon"}, id="self-closing"),
        pytest.param("Enter <username>", set[str](), id="text-in-angle-brackets"),
        pytest.param("<Not Available>", set[str](), id="words-in-angle-brackets"),
    ],
)
def test_tags(text: str, expected: set[str]) -> None:
    assert set(tags(text)) == expected


def test_tags_as_written() -> None:
    assert tags('<a href="x">there</a>') == {"<a": '<a href="x">', "</a": "</a>"}


def test_replace_placeholders() -> None:
    assert replace_placeholders("<b>%s</b> од {n}", "{}") == " {}  од {}"


@pytest.mark.parametrize(
    ("text", "words"),
    [
        pytest.param("Delete <b>{name}</b>, %s?", ["Delete", ",", "?"], id="plain"),
        pytest.param("{n, plural, one {# day} other {# days}}", ["#", "day", "#", "days"], id="icu"),
        pytest.param("{n, plural, one {a day", ["{n,", "plural,", "one", "{a", "day"], id="broken-icu"),
    ],
)
def test_visible(text: str, words: list[str]) -> None:
    assert visible(text).split() == words
