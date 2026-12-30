import pytest
import yaml

from glossary.yaml12 import parse_yaml


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("[true, false]", [True, False], id="booleans"),
        pytest.param("[yes, no, on, off, True]", ["yes", "no", "on", "off", "True"], id="words stay text"),
        pytest.param("2026-12-28", "2026-12-28", id="date stays text"),
        pytest.param("[5, null, 1.5]", [5, None, 1.5], id="numbers and null"),
        pytest.param("on: {by: M}", {"on": {"by": "M"}}, id="on is a key"),
        pytest.param("[&a {x: 1}, {<<: *a, y: 2}]", [{"x": 1}, {"x": 1, "y": 2}], id="merged mapping"),
    ],
)
def test_values(text: str, expected: object) -> None:
    assert parse_yaml(text) == expected


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param("a: 1\na: 2\n", "duplicate key 'a'", id="duplicate key"),
        pytest.param("- x: {b: 1, b: 2}\n", "duplicate key 'b'", id="duplicate key inside"),
        pytest.param("? [a, b]\n: 1\n", "unhashable key", id="list as a key"),
        pytest.param("a: [\n", "expected the node content", id="syntax"),
    ],
)
def test_errors(text: str, message: str) -> None:
    with pytest.raises(yaml.YAMLError, match=message):
        parse_yaml(text)
