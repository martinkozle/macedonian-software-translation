import os
import subprocess
import sys
from pathlib import Path

import pytest

import terms

HEADER = "en\tpos\tmk\tnever\tsense\tnote"


def run(monkeypatch: pytest.MonkeyPatch, *arguments: str) -> None:
    monkeypatch.setattr(sys, "argv", ["terms.py", *arguments])
    terms.main()


def test_texts(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    run(monkeypatch, "Deleted {count} albums", "zzz")
    header, *rows = capsys.readouterr().out.splitlines()
    assert header == HEADER
    assert {row.split("\t")[0] for row in rows} == {"album", "delete"}


def test_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "en.json"
    path.write_text('{"delete": "Albums"}', encoding="utf-8")
    run(monkeypatch, "--file", str(path))
    assert [row.split("\t")[0] for row in capsys.readouterr().out.splitlines()] == ["en", "album"]


def test_all(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    run(monkeypatch, "--all")
    output = capsys.readouterr()
    assert output.out.splitlines()[0] == HEADER
    assert output.err == f"{len(output.out.splitlines()) - 1} rows\n"


def test_no_such_file(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(SystemExit, match="cannot read the file: "):
        run(monkeypatch, "--file", "none.json")


def test_no_arguments(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="2"):
        run(monkeypatch)
    assert "give a text, --file or --all" in capsys.readouterr().err


def test_windows_pipe() -> None:
    """The command prints UTF-8 also where the default for pipes is another encoding."""
    process = subprocess.run(
        [sys.executable, terms.__file__, "Add album"],
        capture_output=True,
        check=True,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    assert "албум" in process.stdout.decode("utf-8")
