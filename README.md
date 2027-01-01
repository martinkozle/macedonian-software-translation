# English to Macedonian software glossary

[Македонски](README.mk.md)

A glossary and a short guide for translating software from English into Macedonian. Each entry covers one meaning of an English word. It gives the Macedonian word, the reason, the words that were not chosen, and older sources on both sides.

It is for people who translate apps and websites, for developers who add Macedonian to their program, and for anyone who gives translation work to a language model.

**[Check a translation file in the browser](https://prevod.popovski.me/en/)**: the page marks the mistakes that a script can find. The file stays on your computer.

This is not an official standard. No institution has approved it.

## How it was made

- AI agents did the research, wrote the entries and drafted the guide. This text is their draft too.
- Martin, the maintainer, is a native speaker, not a linguist. He decided some of the contested words and some basic ones.
- **A person has read only a part of the glossary.** Most entries have been checked only by other agents and by scripts.
- The field `status` shows the difference. `reviewed` means that Martin decided the word. It does not mean that he checked every source in the entry. `proposed` means that no person has confirmed it. `disputed` means that good sources disagree, whoever chose the word used for now.

If you find a mistake, please report it.

## What is here

| File or folder | Content |
|---|---|
| [GUIDE.md](GUIDE.md) | Short handbook: common mistakes, forms, plurals, punctuation, disputed terms |
| [skills/](skills/macedonian-software-translation/SKILL.md) | A skill for AI agents: instructions with the rules that models break, a term table and two scripts |
| [METHOD.md](METHOD.md) | What counts as evidence and how a term is changed |
| [dist/GLOSSARY.md](dist/GLOSSARY.md) | The glossary for reading |
| `terms/` | The entries as YAML. Changes are made here |
| `verbs.yaml` | Forms of common verbs that have no entry in `terms/`. The script that finds mistakes uses them |
| `sources.yaml` | Every source, with its date, licence and grade |
| `counts.tsv` | The search patterns and the counts given in the entries and the handbook |
| [site/](site/README.md) | The web page that checks translation files |
| [IMMICH.md](IMMICH.md) | How the Macedonian translation of Immich was made |

## For AI agents

Claude Code, as a plugin:

```
/plugin install macedonian-software-translation --marketplace martinkozle/macedonian-software-translation
```

Codex, Cursor and other agents, or Claude Code without the plugin:

```sh
npx skills add martinkozle/macedonian-software-translation
```

Antigravity, as a plugin:

```sh
agy plugin install https://github.com/martinkozle/macedonian-software-translation
```

[The website](https://prevod.popovski.me/en/#agent) has buttons that open VS Code, Claude Code, Codex or Cursor with the installation filled in.

Then ask the agent to translate your app into Macedonian or to review a translation. The skill makes it look up the terms, follow the rules and run a script that finds common mistakes, such as Latin letters in Cyrillic words, wrong forms of verbs, missing short pronouns, wrong plural forms and missing placeholders. The script works without an agent too, for JSON, ARB, PO (gettext), XLIFF and Android `strings.xml` files, and for longer texts in two Markdown or `.txt` files with the same paragraphs:

```sh
python3 skills/macedonian-software-translation/scripts/check.py en.json mk.json
```

It cannot tell whether a sentence sounds right. Let a native speaker read the result.

## How to use the files in `dist/`

The files are generated from `terms/`. Do not edit them.

| File | Use it for |
|---|---|
| `GLOSSARY.md` | Reading and searching |
| `mk.tbx` | Weblate and other tools that read TBX. Wrong terms are separate entries marked as forbidden |
| `weblate.csv` | A Weblate glossary that cannot take TBX. It has no marks for forbidden terms |
| `glotpress.csv` | GlotPress, the tool of WordPress |

Try the import on a test project first. An import into a live Weblate or GlotPress has not been tested.

If your project already has a glossary, keep it. Consistency inside one app matters more than any single choice made here.

## How a word is chosen

1. **Meaning first.** Many disputes are two meanings of one English word. Each meaning has its own entry.
2. **Then whether the word is correct.** That is checked in dictionaries, the orthography and grammars.
3. **Among correct words**, the choice goes to the one with a single meaning on the screen, with a usable verb and noun, and short enough for a button. Familiarity can decide too.
4. **Arguments for and against.** A disputed entry also gives the arguments against our choice. If most people use the other word, it says so.

Only text from before December 2022 counts as evidence. Later text may come from a language model, and then it does not show what people chose. Later sources are listed, but marked.

Sources that are not software have a grade:

| Grade | Meaning |
|---|---|
| A | Original Macedonian writing by people who know the subject |
| B | Human translations, dictionaries and official texts |
| C | Everyday use: familiar, not necessarily correct |
| D | Later than November 2022, or without a date |

Grades A to C are for text from before the cut-off. Different kinds of source are never added together, and several texts by one author count as one source. [METHOD.md](METHOD.md#evidence) explains the method.

When no older source exists, the entry says that the choice is a judgement.

## How to disagree

- **A word is wrong or a source is misread:** open an issue. Name the entry and say what is wrong.
- **You prefer another word:** open an issue or a pull request for one term. Add a dictionary entry or a source from before December 2022, and an example sentence.

One good argument is enough to change a `proposed` entry. Taste alone does not change a `reviewed` one. You do not have to be a linguist to take part.

After a change in `terms/` or `verbs.yaml`, run:

```sh
uv run scripts/validate.py
uv run scripts/build.py
```

After a change in a script, run:

```sh
uv run ruff format
uv run ruff check
uv run ty check
uv run pytest
```

## Licences

| Part | Licence |
|---|---|
| The glossary, the guide and all other texts and data | [CC0 1.0](LICENSE): use them for anything, without naming us |
| The scripts, also those in the skill, `site/` and `tests/` | [MIT](LICENSE-MIT) |

CC0 covers our own words: the choices, definitions and reasons. It does not cover the short quotations from programs, glossaries and books under *Precedents*. They stay under the terms of their owners, which `sources.yaml` names. A citation does not mean that the source agrees with us.

The texts that were searched are not in this repository, because many of them may not be passed on. Counts from them therefore cannot be repeated from here alone.
