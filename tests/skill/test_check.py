import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

import check

PO = """\
msgid ""
msgstr "Plural-Forms: nplurals=3; plural=0;\\n"

msgid "%d file"
msgid_plural "%d files"
msgstr[0] "%d датотека"
msgstr[1] "датотеки"

#, fuzzy
msgid "Add"
msgstr "Додади"
"""


@dataclass(frozen=True)
class Output:
    exit_code: int
    findings: str
    summary: str


class Command:
    """Runs check.py in an empty folder."""

    def __init__(
        self, folder: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        monkeypatch.chdir(folder)
        self._folder = folder
        self._monkeypatch = monkeypatch
        self._capsys = capsys

    def write(self, name: str, text: str) -> None:
        (self._folder / name).write_bytes(text.encode("utf-8"))

    def run(self, *arguments: str) -> Output:
        self._monkeypatch.setattr(sys, "argv", ["check.py", *arguments])
        exit_code = check.main()
        printed = self._capsys.readouterr()
        return Output(exit_code, findings=printed.out, summary=printed.err)


@pytest.fixture
def command(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Command:
    return Command(tmp_path, monkeypatch, capsys)


def test_po_file(command: Command) -> None:
    command.write("mk.po", PO)
    assert command.run("mk.po") == Output(
        exit_code=1,
        findings=(
            "warning: header: Plural-Forms should be: nplurals=2; plural=(n%10==1 && n%100!=11) ? 0 : 1;\n"
            "error: %d file [1]: %d is missing\n"
        ),
        summary="2 texts checked, 1 errors, 1 warnings, 0 words to look at, 1 without a translation\n",
    )


def test_json_files(command: Command) -> None:
    command.write(
        "en.json", '{"a": {"b": "Add"}, "c": "Open", "f_one": "{{count}} file", "f_other": "{{count}} files"}'
    )
    command.write(
        "mk.json", '{"a": {"b": "Додади"}, "f_one": "една датотека", "f_other": "{{count}} датотеки"}'
    )
    output = command.run("en.json", "mk.json")
    assert output.exit_code == 1
    assert "error: a.b: „Додади“" in output.findings
    assert "error: f_one: {{count}} is missing" in output.findings
    assert "1 without a translation" in output.summary


@pytest.mark.parametrize(
    ("content", "errors"),
    [
        pytest.param(
            'msgid "One file"\nmsgid_plural "{n} files"\nmsgstr[0] "{n} датотека"\nmsgstr[1] "{n} датотеки"',
            0,
            id="number-in-the-form-one",
        ),
        pytest.param(
            'msgid "Add"\nmsgstr "Додај"\nmsgid "Open"\nmsgstr "Додади"', 1, id="entries-without-empty-line"
        ),
        pytest.param('msgid "Add"\r\nmsgstr ""\r\n"Додади"\r\n', 1, id="windows-line-ends"),
    ],
)
def test_errors_in_po(command: Command, content: str, errors: int) -> None:
    command.write("mk.po", content)
    assert command.run("mk.po").findings.count("error:") == errors


@pytest.mark.parametrize(
    ("english", "macedonian", "errors"),
    [
        pytest.param(
            '{"f_one": "1 file", "f_other": "{{count}} files"}',
            '{"f_one": "{{count}} датотека", "f_other": "{{count}} датотеки", "f_zero": "Нема датотеки"}',
            0,
            id="i18next",
        ),
        pytest.param(
            '{"f": {"one": "1 file", "other": "{{count}} files"}}',
            '{"f": {"one": "1 датотека", "other": "{{count}} датотеки"}}',
            1,
            id="rails-one-without-number",
        ),
        pytest.param(
            '{"p_ordinal_other": "{{count}}th"}',
            '{"p_ordinal_many": "{{count}}-ми", "p_ordinal_other": "{{count}}-ти"}',
            0,
            id="ordinal",
        ),
        pytest.param(
            '{"f_other": "{{count}} files"}',
            '{"f_few": "{{count}} датотеки", "f_other": "{{count}} датотеки"}',
            1,
            id="wrong-form",
        ),
        pytest.param('{"how_many": "How many?"}', '{"how_many": "Колку?"}', 0, id="not-a-plural-key"),
    ],
)
def test_errors_in_json(command: Command, english: str, macedonian: str, errors: int) -> None:
    command.write("en.json", english)
    command.write("mk.json", macedonian)
    assert command.run("en.json", "mk.json").findings.count("error:") == errors


def test_xliff_file(command: Command) -> None:
    command.write(
        "mk.xlf",
        '<xliff version="1.2"><file original="x"><body><trans-unit id="hi"><source>Hi <x id="1"/></source>'
        "<target>Здраво</target></trans-unit><trans-unit id='add'><source>Add</source></trans-unit>"
        "</body></file></xliff>",
    )
    assert command.run("mk.xlf") == Output(
        exit_code=1,
        findings="error: hi: missing tags: <x-1>\n",
        summary="1 texts checked, 1 errors, 0 warnings, 0 words to look at, 1 without a translation\n",
    )


def test_markdown_files(command: Command) -> None:
    command.write("en.md", "# Add\n\nDelete the album.\n")
    command.write("mk.md", "# Додади\n\nИзбриши албумот.\n")
    assert command.run("en.md", "mk.md").findings.splitlines() == [
        "error: line 1: „Додади“: the imperative ends in -дај: додај, создај",
        "warning: line 3: „Избриши албумот“: a definite object also needs го, ја or ги before it: "
        "Избриши го албумот",
    ]


def test_android_files(command: Command) -> None:
    text = '<resources><plurals name="days"><item quantity="{}">{}</item></plurals></resources>'
    command.write("en.xml", text.format("other", "%d days"))
    command.write("mk.xml", text.format("few", "%d дена"))
    output = command.run("en.xml", "mk.xml")
    assert output.findings.splitlines() == [
        "error: days [few]: Macedonian has only the forms one and other",
        'error: days: there is no form "other"',
    ]


def test_pair_without_errors(command: Command) -> None:
    summary = "1 texts checked, 0 errors, 0 warnings, 0 words to look at\n"
    assert command.run("--pair", "Add", "Додај") == Output(exit_code=0, findings="", summary=summary)


def test_terms_are_grouped(command: Command) -> None:
    pairs = [argument for number in "1234" for argument in ("--pair", f"Delete {number}", f"Бриши {number}")]
    output = command.run(*pairs)
    assert output.exit_code == 0
    assert output.findings.endswith("4 texts: Delete 1, Delete 2, Delete 3 …\n")


def test_only_errors(command: Command) -> None:
    output = command.run("--errors", "--pair", "Delete?", "Бриши", "--pair", "Add", "Додади")
    assert [line.split(":")[0] for line in output.findings.splitlines()] == ["error"]


@pytest.mark.parametrize(
    "files",
    [
        pytest.param(["none.po"], id="no-such-file"),
        pytest.param(["mk.po", "mk.po"], id="two-po-files"),
    ],
)
def test_unreadable_files(command: Command, files: list[str]) -> None:
    with pytest.raises(SystemExit, match="cannot read the files: "):
        command.run(*files)


def test_no_arguments(command: Command, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="2"):
        command.run()
    assert "give one .po" in capsys.readouterr().err


def test_windows_pipe() -> None:
    """The command runs from another folder, and prints UTF-8 where the default is another encoding."""
    process = subprocess.run(
        [sys.executable, check.__file__, "--pair", "Add", "Додади"],
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    assert process.returncode == 1
    assert "„Додади“" in process.stdout.decode("utf-8")
