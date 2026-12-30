import json
from pathlib import Path

import pytest

import count

HEADER = "entry\tscope\tfrom\tenglish\tmacedonian\tprojects\tstrings\n"


@pytest.fixture
def corpus(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Three old texts from two projects. count.py looks for counts.tsv in the folder above."""
    monkeypatch.setattr(count, "ROOT", tmp_path)
    folder = tmp_path / "corpus"
    folder.mkdir()
    texts = {"aosp-settings": ["Избриши", "Бриши"], "vlc": ["Избриши"]}
    dates = [{"source": source, "key": "*", "era": "before"} for source in texts]
    (folder / "dates.jsonl").write_text("\n".join(json.dumps(date) for date in dates), encoding="utf-8")
    for source, translations in texts.items():
        rows = [{"key": text, "en": "Delete", "mk": text} for text in translations]
        (folder / f"{source}.jsonl").write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    return folder


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        pytest.param(["elet"], "2 projects, 3 strings\n", id="part of a text"),
        pytest.param(["elet", "--label"], "0 projects, 0 strings\n", id="label"),
        pytest.param(["delete", "избриши", "--label"], "2 projects, 2 strings\n", id="translation"),
        pytest.param(["delete", "--from", "google"], "1 projects, 2 strings\n", id="publisher"),
        pytest.param(["delete", "--show"], "2 projects, 3 strings\nandroid 2, vlc 1\n", id="show"),
    ],
)
def test_query(corpus: Path, capsys: pytest.CaptureFixture[str], arguments: list[str], expected: str) -> None:
    assert count.main(["--corpus", str(corpus), *arguments]) == 0
    assert capsys.readouterr().out == expected


def test_query_needs_a_pattern(corpus: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="2"):
        count.main(["--corpus", str(corpus)])
    assert "give an English regex or --check" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("rows", "status", "expected"),
    [
        pytest.param("delete\tlabel\tall\tdelete\t\t2\t3\n", 0, "1 rows, 0 changed\n", id="unchanged"),
        pytest.param(
            "delete\tlabel\tall\tdelete\t\t2\t4\ndelete\ttext\tgoogle\tdelete\tбриши\t2\t1\n",
            1,
            "delete: (all) was 2/4, is 2/3\ndelete: бриши was 2/1, is 1/1\n2 rows, 2 changed\n",
            id="changed",
        ),
    ],
)
def test_check(
    corpus: Path,
    capsys: pytest.CaptureFixture[str],
    rows: str,
    status: int,
    expected: str,
) -> None:
    (corpus.parent / "counts.tsv").write_text(HEADER + rows, encoding="utf-8")
    assert count.main(["--corpus", str(corpus), "--check"]) == status
    assert capsys.readouterr().out == expected
