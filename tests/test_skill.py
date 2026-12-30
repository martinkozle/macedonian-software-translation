"""Run: python3 -m unittest discover tests"""

import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "macedonian-software-translation" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check  # noqa: E402
import messages  # noqa: E402

import terms  # noqa: E402

ROWS = terms.load()


def levels(en, mk):
    return [level for level, _ in check.check(en, mk, ROWS)]


class Check(unittest.TestCase):
    def test_good(self):
        for en, mk in [
            ("Add album", "Додај албум"),
            ("Loading...", "Се вчитува…"),
            ("Delete {name}?", "Да се избрише „{name}“?"),
            ("Select all", "Избери сѐ"),
            ("%d of %d files", "%d од %d датотеки"),
            ("100% complete", "100 % завршено"),
            ("Enter the URL (from the server)", "Внесете ја URL-адресата (на серверот)"),
            ("Open <b>Docker</b>", "Отвори го <b>Docker</b>"),
            (
                "{count, plural, one {# file} other {# files}} left",
                "{count, plural, one {Останува # датотека} other {Остануваат # датотеки}}",
            ),
            (
                "{n, plural, one {this file} other {these # files}}",
                "{n, plural, =1 {оваа датотека} one {# датотека} other {овие # датотеки}}",
            ),
            ("%s of %s", "%2$s од %1$s"),
            ("%d days", "%1$d дена"),
            ("%dMB free", "%d MB слободни"),
            ("%dx%d pixels", "%d × %d пиксели"),
            ("Русский", "Русский"),
            ("Bulgarian (Български)", "бугарски (Български)".capitalize().replace("български", "Български")),
            ("<Not Available>", "<Недостапно>"),
            ("Enter <username>", "Внесете <корисник>"),
            ("Even safer", "Се уште побезбедно"),
            ("Email address", "Адреса за e-mail"),
            ("{name} shared {name}'s album", "{name} сподели албум"),
            ("Webhook URL", "URL-адреса за webhook"),
            (
                "{g, select, male {his} female {her} other {their}} album",
                "{g, select, other {Нивниот}} албум".replace("Нивниот", "нивниот"),
            ),
            ("Log on to the server", "Најавете се на серверот"),
            ("Enable remote access", "Овозможи пристап од далечина"),
            ("It''s {n, plural, one {#} other {#}}", "Тоа е {n, plural, one {#} other {#}}"),
        ]:
            self.assertEqual(levels(en, mk), [], (en, mk, check.check(en, mk, ROWS)))

    def test_errors(self):
        for en, mk in [
            ("Add", "Додади"),
            ("Download", "Превземи"),
            ("Support", "Подршка"),
            ("Still here", "Сеуште тука"),
            ("Unknown", "Непознатo"),
            ("Select all", "Избери сè"),
            ("Select all", "Избери се\u0300"),
            ("Page", "Страницы"),
            ("Delete {name}", "Избриши"),
            ("Hi %s", "Здраво %d"),
            ("%s of %d", "%d од %s"),
            ("Hello <0>you</0>", "Здраво"),
            ("In a file", "Во a датотека".replace("a", "o")),
            ("<b>Go</b>", "Оди"),
            ("Name: ", "Име:"),
            ("{n, plural, one {# day} other {# days}}", "{n, plural, one {1 ден} other {# дена}}"),
            ("{n, plural, one {# day} other {# days}}", "{n, plural, one {# ден} few {# дена} other {# дена}}"),
            ("{n, plural, one {# day} other {# days}}", "{n, plural, one {# ден} other {# дена}"),
            ("{a, select, x {X} other {Y}}", "{a, select, z {X} other {Y}}"),
        ]:
            self.assertIn("error", levels(en, mk), (en, mk))

    def test_warnings(self):
        for en, mk in [
            ("Any file", "Било која датотека"),
            ("5 days", "5 денови"),
            ("PIN", "PIN-от"),
            ("Files", "Датотека/и"),
            ('The "x" file', 'Датотеката "икс"'),
            ("Really?", "Навистина"),
            ("Save changes", "Save changes"),
        ]:
            self.assertIn("warning", levels(en, mk), (en, mk))

    def test_term(self):
        self.assertIn("term", levels("Delete album", "Бриши албум"))

    def test_files(self):
        po = (
            'msgid ""\nmsgstr "Plural-Forms: nplurals=3; plural=0;\\n"\n\nmsgid "%d file"\nmsgid_plural "%d files"\n'
            'msgstr[0] "%d датотека"\nmsgstr[1] "датотеки"\n\n#, fuzzy\nmsgid "Add"\nmsgstr "Додади"\n'
        )
        with tempfile.TemporaryDirectory() as d:
            for name, text in {
                "mk.po": po,
                "en.json": '{"a": {"b": "Add"}, "c": "Open", "f_one": "{{count}} file", "f_other": "{{count}} files"}',
                "mk.json": '{"a": {"b": "Додади"}, "f_one": "една датотека", "f_other": "{{count}} датотеки"}',
            }.items():
                Path(d, name).write_text(text, encoding="utf-8")

            def run(*files):
                r = subprocess.run(
                    [sys.executable, str(SCRIPTS / "check.py"), *files],
                    cwd=d,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                return r.returncode, r.stdout + r.stderr

            code, out = run("mk.po")
            self.assertEqual((code, out.count("error:")), (1, 1), out)
            self.assertIn("Plural-Forms", out)
            for text, errors in [
                ('"One file"\nmsgid_plural "{n} files"\nmsgstr[0] "{n} датотека"\nmsgstr[1] "{n} датотеки"', 0),
                ('"Add"\nmsgstr "Додај"\nmsgid "Open"\nmsgstr "Додади"', 1),
                ('"Add"\r\nmsgstr ""\r\n"Додади"\r\n', 1),
            ]:
                Path(d, "x.po").write_bytes(("msgid " + text).encode())
                self.assertEqual(run("x.po")[1].count("error:"), errors, text)
            for a, b, errors in [
                (
                    '{"f_one": "1 file", "f_other": "{{count}} files"}',
                    '{"f_one": "{{count}} датотека", "f_other": "{{count}} датотеки", "f_zero": "Нема датотеки"}',
                    0,
                ),
                (
                    '{"f": {"one": "1 file", "other": "{{count}} files"}}',
                    '{"f": {"one": "1 датотека", "other": "{{count}} датотеки"}}',
                    1,
                ),
                (
                    '{"p_ordinal_other": "{{count}}th"}',
                    '{"p_ordinal_many": "{{count}}-ми", "p_ordinal_other": "{{count}}-ти"}',
                    0,
                ),
                (
                    '{"f_other": "{{count}} files"}',
                    '{"f_few": "{{count}} датотеки", "f_other": "{{count}} датотеки"}',
                    1,
                ),
                ('{"how_many": "How many?"}', '{"how_many": "Колку?"}', 0),
            ]:
                Path(d, "a.json").write_text(a, encoding="utf-8")
                Path(d, "b.json").write_text(b, encoding="utf-8")
                self.assertEqual(run("a.json", "b.json")[1].count("error:"), errors, b)
            self.assertNotIn("Traceback", run("none.po")[1] + run("mk.po", "mk.po")[1])
            code, out = run("en.json", "mk.json")
            self.assertIn("a.b: „Додади“", out)
            self.assertIn("f_one", out)
            self.assertIn("1 without a translation", out)


class Terms(unittest.TestCase):
    def test_tables(self):
        root = SCRIPTS.parent.parent.parent
        for file in (terms.TABLE, root / "counts.tsv"):
            with open(file, encoding="utf-8", newline="") as f:
                self.assertEqual(len({len(row) for row in csv.reader(f, delimiter="\t", strict=True)}), 1, file)

    def test_find(self):
        self.assertIn("албум", [r["mk"] for r in terms.find(ROWS, "Deleted 3 albums")])
        self.assertEqual(terms.find(ROWS, "zzz"), [])

    def test_visible(self):
        self.assertEqual(
            terms.find(ROWS, messages.visible("{count, plural, one {#} other {# {query}}} %s <link>x</link>")), []
        )

    def test_windows_pipe(self):
        r = subprocess.run(
            [sys.executable, str(SCRIPTS / "terms.py"), "Add album"],
            capture_output=True,
            env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        )
        self.assertIn("албум", r.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
