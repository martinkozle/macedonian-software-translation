"""The note that a translation tool shows next to the preferred term."""

from glossary.model import Entry
from glossary.text import one_line


def forms_text(entry: Entry) -> str:
    """The forms in one line: "gender: f, plural: сметки", or only the name for "invariable"."""
    names = [(form.name.replace("_", " "), form.text) for form in entry.forms]
    return ", ".join(name if text is None else f"{name}: {text}" for name, text in names)


def translator_note(entry: Entry) -> str:
    parts = [
        forms_text(entry),
        one_line(entry.reason),
        one_line(entry.context),
        *(f"Not {rejected.term}: {one_line(rejected.why)}" for rejected in entry.rejected),
        f"Status: {entry.status}.",
    ]
    return " ".join(sentence(part) for part in parts if part)


def sentence(text: str) -> str:
    """The text with a full stop, if it has no sign at the end."""
    return text if text.endswith((".", "!", "?")) else f"{text}."
