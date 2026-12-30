import json
from pathlib import Path

import pytest

from glossary.counting import (
    Query,
    RecordedCount,
    Scope,
    Translation,
    count,
    load_old_translations,
    read_recorded_counts,
)

TRANSLATIONS = [
    Translation("android", "Delete", "Избриши"),
    Translation("android", "Delete file", "Избриши датотека"),
    Translation("chrome", "Delete", "Бриши"),
    Translation("kde", "delete", "избриши"),
    Translation("kde", "Do not delete", "Не избришувај"),
]


def _write_lines(path: Path, *rows: dict[str, str]) -> None:
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        pytest.param(Query("delete", "избриши", Scope.LABEL, "all"), {"android": 1, "kde": 1}, id="label"),
        pytest.param(
            Query("delete", "", Scope.LABEL, "all"),
            {"android": 1, "chrome": 1, "kde": 1},
            id="label, any translation",
        ),
        pytest.param(Query("delete", "", Scope.LABEL, "google"), {"android": 1, "chrome": 1}, id="publisher"),
        pytest.param(
            Query("delete", "избриш", Scope.TEXT, "all"), {"android": 2, "kde": 2}, id="inside a text"
        ),
        pytest.param(Query("delete", "риши", Scope.TEXT, "all"), {}, id="not at the start of a word"),
        pytest.param(
            Query("delete", "", Scope.TEXT, "all"),
            {"android": 2, "chrome": 1, "kde": 2},
            id="text, any translation",
        ),
        pytest.param(Query("file$", "", Scope.TEXT, "professional"), {"android": 1}, id="regular expression"),
        pytest.param(Query("delete", "", Scope.TEXT, "microsoft"), {}, id="publisher without a match"),
    ],
)
def test_count(query: Query, expected: dict[str, int]) -> None:
    assert count(TRANSLATIONS, query) == expected


@pytest.mark.parametrize(
    ("source", "project"),
    [
        ("aosp-settings", "android"),
        ("chromium-ios", "chrome"),
        ("commons-android", "wikimedia"),
        ("owncloud", "nextcloud"),
        ("kde3", "kde"),
        ("mio-poimnik-2009", "government"),
        ("vlc", "vlc"),
    ],
)
def test_project_of_a_source(tmp_path: Path, source: str, project: str) -> None:
    _write_lines(tmp_path / "dates.jsonl", {"source": source, "key": "*", "era": "before"})
    _write_lines(tmp_path / f"{source}.jsonl", {"key": "k", "en": "_Save &as...", "mk": "Зачувај _како… "})
    assert load_old_translations(tmp_path) == [Translation(project, "Save as", "Зачувај како")]


@pytest.mark.parametrize(
    ("dates", "is_old"),
    [
        pytest.param([{"key": "k", "era": "before"}], True, id="key"),
        pytest.param([{"key": "k", "era": "after"}], False, id="too new"),
        pytest.param([{"key": "other", "era": "before"}], False, id="no date"),
        pytest.param(
            [{"key": "*", "era": "before"}, {"key": "k", "era": "after"}], False, id="key before source"
        ),
        pytest.param(
            [{"key": "k", "era": "after"}, {"key": "k", "en": "Save", "mk": "Зачувај", "era": "before"}],
            True,
            id="text before key",
        ),
        pytest.param(
            [{"key": "k", "en": "Save", "mk": "Сними", "era": "before"}], False, id="date of another text"
        ),
    ],
)
def test_most_exact_date_decides(tmp_path: Path, dates: list[dict[str, str]], is_old: bool) -> None:
    _write_lines(tmp_path / "dates.jsonl", *({"source": "app", **date} for date in dates))
    _write_lines(tmp_path / "app.jsonl", {"key": "k", "en": "Save", "mk": "Зачувај"})
    assert bool(load_old_translations(tmp_path)) is is_old


@pytest.mark.parametrize(
    ("source", "row", "is_counted"),
    [
        pytest.param("app", {"en": "Save", "mk": "Зачувај", "origin": "community"}, True, id="usual"),
        pytest.param("app", {"en": "Save", "mk": ""}, False, id="no Macedonian"),
        pytest.param("app", {"en": "", "mk": "Зачувај"}, False, id="no English"),
        pytest.param("app", {"en": "Save", "mk": "Зачувај", "origin": "unknown"}, False, id="unknown origin"),
        pytest.param(
            "signal-ios",
            {"en": "Save", "mk": "Зачувај", "origin": "unknown"},
            True,
            id="Signal, unknown origin",
        ),
        pytest.param("academic", {"en": "Save", "mk": "Зачувај"}, False, id="academic"),
        pytest.param("finki-ui", {"en": "Save", "mk": "Зачувај"}, False, id="university course"),
    ],
)
def test_which_rows_count(tmp_path: Path, source: str, row: dict[str, str], is_counted: bool) -> None:
    _write_lines(tmp_path / "dates.jsonl", {"source": source, "key": "*", "era": "before"})
    _write_lines(tmp_path / f"{source}.jsonl", {"key": "k", **row})
    assert bool(load_old_translations(tmp_path)) is is_counted


def test_read_recorded_counts(tmp_path: Path) -> None:
    path = tmp_path / "counts.tsv"
    path.write_text(
        "entry\tscope\tfrom\tenglish\tmacedonian\tprojects\tstrings\nsave\tlabel\tgoogle\t^save$\t\t2\t5\n",
        encoding="utf-8",
    )
    query = Query("^save$", "", Scope.LABEL, "google")
    assert read_recorded_counts(path) == [RecordedCount("save", query, projects=2, strings=5)]
