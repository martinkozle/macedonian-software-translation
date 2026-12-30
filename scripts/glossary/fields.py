"""Reading typed values out of data from YAML and JSON."""

from collections.abc import Mapping


class Fields:
    """One mapping from a file. A field that is missing or null reads as empty.

    It does not complain about wrong types: schema.json does that before an entry is read, and
    checks/sources.py afterwards for a source.
    """

    def __init__(self, data: object) -> None:
        self._data: Mapping[object, object] = data if isinstance(data, Mapping) else {}

    def text(self, name: str) -> str:
        value = self._data.get(name)
        return str(value) if value else ""

    def flag(self, name: str) -> bool:
        return bool(self._data.get(name))

    def fields(self, name: str) -> "Fields":
        return Fields(self._data.get(name))

    def list_of_fields(self, name: str) -> list["Fields"]:
        value = self._data.get(name)
        return [Fields(item) for item in value] if isinstance(value, list) else []

    def texts(self, name: str) -> tuple[str, ...]:
        """A list of texts; a single text counts as a list of one."""
        value = self._data.get(name)
        if isinstance(value, list):
            return tuple(str(item) for item in value)
        return (str(value),) if value else ()

    def items(self) -> list[tuple[str, object]]:
        return [(str(name), value) for name, value in self._data.items()]

    def __bool__(self) -> bool:
        return bool(self._data)
