# How the words are chosen

AI agents researched and wrote this page; a person has read only a part of it.

What counts as evidence in this glossary, what the fields of an entry mean, and how to change a term. The rules for writing are in the [handbook](GUIDE.md) for people and in the [skill](skills/macedonian-software-translation/SKILL.md) for AI agents.

## Evidence

The glossary rests on what people wrote before language models could write it for them.

- **Cut-off: 30 November 2022.** ChatGPT was released that day. A Macedonian text from after it may be the output of a model, and a model repeats the words it has seen most. Such text cannot show what people chose. Reasons and counts therefore use only text that is shown to be older.
- **Era of a precedent.** `before`: an archive, a repository or a printed date shows that the text existed by the cut-off; `date` is the oldest version found, so the text may be older still. `after`: the text is newer. It is listed when readers will want to know it, for example what a phone shows today, but it proves nothing by itself. `unknown`: no date could be found, so it is treated like `after`.
- **What counts, best first.** (1) The orthography, the grammar and the digital dictionary, for whether a word and a form are Macedonian. (2) Original Macedonian writing by people who teach or research the subject: theses and course descriptions from the universities in Skopje, Štip and Bitola, 2010 to 2021 (`academic`). Nobody translated these sentences, so they show the words an author reaches for. (3) Translations by professional publishers. (4) Translations by volunteer projects.
- **Usage is a separate question.** What people read and type (websites, the press, forums, the interfaces of Macedonian sites) shows which word is familiar. It does not show which one is correct, and it never outvotes a dictionary on that point. When both words are correct, familiarity may decide.
- **Kinds are never added together.** A dictionary, a program and a forum answer three different questions, and their units differ: projects, documents, sites, writers. For a word that people argue about, the field `evidence` gives one finding per kind of source and the day it was read. Compare numbers only inside one finding.
- **One person is one voice.** A school book by three authors is one voice, and so is a firm with five websites. Николче Мицкоски worked on the government list of 2009, coordinated the Macedonian Windows 7, and wrote the thesis of 2021 and the article of 2024: where these agree, that is one opinion and not four.
- **Grades.** Sources that are not software carry a grade in `sources.yaml`. **A**: original Macedonian writing by experts, before the cut-off. **B**: human translation, dictionaries and official texts, before the cut-off. **C**: usage before the cut-off, familiar but not necessarily correct. **D**: later or undated. A linguist's article from 2024 has a D for its date; it is cited for its argument and never counted.
- **What does not count.** Machine translation, translated books of unknown origin, web pages without a date, today's Macedonian Wikipedia (a bot replaced words in thousands of its articles in 2009 and 2010), and the number of search results.
- **Projects before strings.** One project counts once, however many programs it has: all of Android is one, and so are Chrome with ChromeOS, KDE, GNOME with MATE, or Wikimedia. A number of strings alone can be the work of one person. Academic works are counted separately.
- **A reason without a precedent says so.** The word "judgement" means that no older source has the term and that the choice rests on meaning and word formation. Such entries usually have the confidence `low`.
- **Checking.** `counts.tsv` holds the numbers about software that `terms/` quotes, with their search patterns. With the corpus at hand, `uv run scripts/count.py --corpus DIR --check` counts them again. Numbers from other kinds of source cannot be counted again this way, because many of the texts may not be passed on; the entry names the source, its period and its unit. A count that was sorted by hand says so.

## How a term is decided and changed

An entry in `terms/` describes one meaning. `schema.json` lists the fields; `scripts/validate.py` checks them.

- `status` is **proposed** (a draft with evidence), **reviewed** (a native speaker decided; `decided` says who and when) or **disputed** (good sources split or a rival has as much behind it, so expect the question). A disputed entry gives both sides with their numbers and says why this word is used for now.
- `confidence` says how strong the older precedents are, not how much we like the word. **high**: several independent projects, professional ones among them, and no strong rival. **medium**: fewer sources, or a strong rival. **low**: hardly any older precedent, or none.
- `rejected` has two levels. **error** is wrong for this meaning and fails a check. **avoid** is correct Macedonian that we do not use. Never call a word an error only because another one was chosen, or when older Macedonian academic works use it.
- `precedents` lists sources that disagree as well. An entry that hides the other side convinces nobody.
- `evidence` is for terms that people argue about: the day of reading and one finding per kind of source, in the order of `schema.json`. Say what is missing or thin, and name the sources. See [Evidence](#evidence).

### Words that a dictionary calls dialectal

The dictionary at drmj.eu marks some very common words as dialectal: позадина, подеси, прилагоди, and седмица for "week". One rule covers them all:

> Between two words for the same thing, take the one without the label, unless it has a second meaning that can be misread on the same screen.

| Marked | Unmarked | Can the unmarked word be misread? | Result |
|---|---|---|---|
| позадина | заднина | no | заднина |
| подеси, подесувања | поставки | no | поставки |
| прилагоди | приспособи | no | приспособи |
| седмица | недела | yes, it is also Sunday | седмица |

- The label alone makes no word an error. All four are understood everywhere, and their level is `avoid` at most.
- Why: the label is the judgement of people who describe the language, and it is the only one we have; to use it against one word and ignore it for another would be arbitrary. The exception exists because a calendar that can be read in two ways is a fault of the interface.
- Against it: these words are what most people write, and a label can be out of date. Where usage is as one-sided as it is for позадина, the entry stays disputed.
- Source: `drmj` for the labels; the rule and its exception are a judgement.

To decide a term, in this order:

1. Read the definition and look at the screen. Many disputes are two meanings of one English word.
2. Look for precedents from before December 2022 in original academic writing, in professional translations and in community projects. Do not count machine translation or later text.
3. Check the word in a dictionary and the forms in the orthography. Treat the label "dialectal" as described above.
4. Among correct words prefer the one that has a single meaning in software, forms a verb and a noun, and is short.
5. Write the reason for a reader who prefers the other word.

To change a term, open an issue or a pull request with one term, a precedent from before December 2022 or a dictionary entry, and an example sentence. Taste alone is not a reason to change a reviewed term, and one good argument is enough to change a proposed one.

After a change, run:

```sh
uv run scripts/validate.py
uv run scripts/build.py
uv run scripts/count.py --corpus DIR --check   # if a reason quotes a new number, add its row to counts.tsv
```
