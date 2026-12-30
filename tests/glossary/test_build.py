from collections.abc import Callable
from pathlib import Path

import pytest

import build

DIST_FILES = ("dist/mk.tbx", "dist/weblate.csv", "dist/glotpress.csv", "dist/GLOSSARY.md")


@pytest.fixture
def terms_tsv(root: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Let build.py work on the test glossary; the folder of the skill exists already."""
    monkeypatch.setattr(build, "ROOT", root)
    path = root / "skills/macedonian-software-translation/references/terms.tsv"
    path.parent.mkdir(parents=True)
    return path


def test_build_writes_all_files(
    root: Path,
    terms_tsv: Path,
    write_terms: Callable[[str, list[str]], None],
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_terms("a.yaml", ["", "{id: open, en: Open, mk: отвори}"])
    write_terms("b.yaml", ["{id: close, en: close, mk: затвори}"])
    assert build.main([]) == 0
    assert [line.split("\t")[0] for line in terms_tsv.read_text(encoding="utf-8").splitlines()] == [
        "en",
        "close",
        "Open",
        "save",
    ]
    written = [*(Path(name) for name in DIST_FILES), terms_tsv.relative_to(root)]
    assert capsys.readouterr().out.splitlines() == [
        *(f"{path}: {(root / path).stat().st_size:,} bytes" for path in written),
        "3 entries from 2 files",
    ]


def test_build_stops_at_errors(
    root: Path,
    terms_tsv: Path,
    write_terms: Callable[[str, list[str]], None],
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_terms("a.yaml", ["mk: зачувaј"])
    assert build.main([]) == 1
    assert capsys.readouterr().err == "validate.py reports 1 errors\n"
    assert not terms_tsv.exists()
    assert not (root / "dist").exists()


def test_allow_errors_builds_from_the_valid_entries(
    terms_tsv: Path, write_terms: Callable[[str, list[str]], None], capsys: pytest.CaptureFixture[str]
) -> None:
    write_terms("a.yaml", ["", "mk: сними", "{id: bad, colour: red}"])
    assert build.main(["--allow-errors"]) == 0
    assert terms_tsv.read_text(encoding="utf-8").splitlines()[1:] == ["save\tverb\tзачувај\t\t\t"]
    captured = capsys.readouterr()
    assert captured.err == "validate.py reports 2 errors\n"
    assert captured.out.endswith("1 entries from 1 files\n")
