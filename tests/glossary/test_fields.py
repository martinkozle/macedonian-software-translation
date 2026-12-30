import pytest

from glossary.fields import Fields


@pytest.mark.parametrize(
    "data", [{}, {"name": None}, None, "text"], ids=["missing", "null", "nothing", "text"]
)
def test_absent_field_is_empty(data: object) -> None:
    fields = Fields(data)
    assert fields.text("name") == ""
    assert fields.flag("name") is False
    assert fields.texts("name") == ()
    assert fields.list_of_fields("name") == []
    assert not fields.fields("name")


def test_values_are_read_as_the_expected_type() -> None:
    fields = Fields({"year": 2017, "yes": True, "one": "a", "many": ["a", 5], "inner": {"b": "c"}})
    assert fields.text("year") == "2017"
    assert fields.flag("yes") is True
    assert fields.texts("one") == ("a",)
    assert fields.texts("many") == ("a", "5")
    assert fields.fields("inner").text("b") == "c"


def test_list_of_fields() -> None:
    fields = Fields({"rows": [{"a": "1"}, {"a": "2"}]})
    assert [row.text("a") for row in fields.list_of_fields("rows")] == ["1", "2"]


def test_items_have_text_names() -> None:
    assert Fields({1: "a", "b": None}).items() == [("1", "a"), ("b", None)]
