from collections.abc import Callable
from pathlib import Path

import pytest

import validate


@pytest.fixture(autouse=True)
def _use_test_glossary(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(validate, "ROOT", root)


def test_good_glossary(
    write_terms: Callable[[str, list[str]], None], capsys: pytest.CaptureFixture[str]
) -> None:
    write_terms("a.yaml", ["", "{id: open, en: open, mk: отвори}"])
    assert validate.main([]) == 0
    assert capsys.readouterr().out == (
        "sources.yaml: 2 sources, 0 errors, 0 warnings\n"
        "verbs.yaml: 1 verbs, 0 errors, 0 warnings\n"
        "a.yaml: 2 valid entries, 0 errors, 0 warnings\n"
        "OK\n"
    )


def test_errors_of_all_checks(
    root: Path, write_terms: Callable[[str, list[str]], None], capsys: pytest.CaptureFixture[str]
) -> None:
    (root / "sources.yaml").write_text(
        "app: {title: App, publisher: Team, url: https://app.example, licence: MIT}\n", encoding="utf-8"
    )
    write_terms("a.yaml", ["colour: red", "mk: зачувaј", "confidence: high"])
    assert validate.main([]) == 1
    assert capsys.readouterr().out == (
        "sources.yaml: 1 sources, 1 errors, 0 warnings\n"
        "  error   app: 'origin' is missing\n"
        "verbs.yaml: 1 verbs, 0 errors, 0 warnings\n"
        "a.yaml: 2 valid entries, 3 errors, 1 warnings\n"
        "  error   save: Additional properties are not allowed ('colour' was unexpected)\n"
        "  error   save: mk: 'зачувaј' mixes Cyrillic with the Latin letter(s) a\n"
        "  warning save: high confidence without a precedent\n"
        "  error   save: duplicate id, first used in a.yaml\n"
        "FAILED\n"
    )


@pytest.mark.parametrize(("arguments", "status"), [([], 0), (["--strict"], 1)], ids=["default", "strict"])
def test_warnings_fail_only_with_strict(
    write_terms: Callable[[str, list[str]], None], arguments: list[str], status: int
) -> None:
    write_terms("a.yaml", ["confidence: high"])
    assert validate.main(arguments) == status


def test_named_files_limit_the_report(
    write_terms: Callable[[str, list[str]], None], capsys: pytest.CaptureFixture[str]
) -> None:
    write_terms("a.yaml", [""])
    write_terms("b.yaml", [""])
    assert validate.main(["terms/a.yaml"]) == 0
    assert capsys.readouterr().out == "a.yaml: 1 valid entries, 0 errors, 0 warnings\nOK\n"
    assert validate.main(["terms/b.yaml", "b.yaml"]) == 1
    assert capsys.readouterr().out == (
        "b.yaml: 1 valid entries, 1 errors, 0 warnings\n"
        "  error   save: duplicate id, first used in a.yaml\n"
        "FAILED\n"
    )


def test_unknown_file(
    write_terms: Callable[[str, list[str]], None], capsys: pytest.CaptureFixture[str]
) -> None:
    write_terms("a.yaml", [""])
    assert validate.main(["terms/none.yaml"]) == 1
    assert capsys.readouterr().out == (
        "none.yaml: 0 valid entries, 1 errors, 0 warnings\n  error   -: no such file in terms/\nFAILED\n"
    )


def test_no_term_files(capsys: pytest.CaptureFixture[str]) -> None:
    assert validate.main([]) == 1
    assert capsys.readouterr().out == (
        "sources.yaml: 2 sources, 0 errors, 0 warnings\n"
        "verbs.yaml: 1 verbs, 0 errors, 0 warnings\n"
        "terms/: 0 valid entries, 1 errors, 0 warnings\n"
        "  error   -: no term files found\n"
        "FAILED\n"
    )


def test_corpus(
    root: Path, write_terms: Callable[[str, list[str]], None], capsys: pytest.CaptureFixture[str]
) -> None:
    (root / "app.jsonl").write_text('{"key": "k1", "en": "Save", "mk": "Сними"}\n', encoding="utf-8")
    write_terms("a.yaml", ["precedents: [{source: app, id: k1, mk: зачувај, supports: true}]"])
    assert validate.main(["--corpus", str(root), "a.yaml"]) == 0
    assert "warning save: precedent not in the corpus: app k1 = зачувај" in capsys.readouterr().out
