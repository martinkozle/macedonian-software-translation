---
name: macedonian-software-translation
description: Translate software text from English into Macedonian (mk), or review an existing Macedonian translation. Use for app and website strings, locale files (JSON, ARB, PO, XLIFF, strings.xml), buttons, menus, error messages, notifications, store texts and product documentation. Contains a glossary of about 500 terms with the words to avoid, rules for button and title forms, plurals, placeholders and punctuation, and a script that finds common mistakes.
license: CC0-1.0 for the texts and data, MIT for scripts/
---

# Translating software into Macedonian

This skill holds the terms that this glossary has chosen and the points where models make mistakes in software texts. The scripts need only Python 3.9 or later. The paths below are relative to this folder; from your project, give the full path to the script. On Windows use `py` instead of `python3`.

## Steps

1. **Look at what the project already has.** Existing Macedonian texts, a glossary or a style guide win over this skill. If the project always uses another correct word, use that word and say so at the end.
2. **Get the terms** that occur in your texts, in batches of up to about 100 strings:
   ```sh
   python3 scripts/terms.py --file en.json      # also .arb, .po, .xlf, .xliff, Android .xml, or plain text
   python3 scripts/terms.py "Sign in to continue" "Trash is empty"
   ```
   `never` lists words not to use for that meaning; the same word can be right for another one. If an English word has several rows, choose by part of speech and `sense`. Read `note`: it has the exceptions. A word without a row is not in the glossary.
3. **Find out where each string appears** when the English is short. "Archive" is a command or a noun, "Empty" a command or a state. Read the key name, the comment and the code. If you cannot tell, note it for step 6.
4. **Translate** with the rules below.
5. **Check**, correct, and check again until no error is left:
   ```sh
   python3 scripts/check.py en.json mk.json     # two files, English first: JSON, ARB, Android strings.xml
   python3 scripts/check.py guide.md guide.mk.md  # Markdown or .txt, English first, paragraph by paragraph
   python3 scripts/check.py mk.po               # one file: .po, .xlf, .xliff, or .tsv with English<tab>Macedonian
   ```
   For other formats, write the pairs to a `.tsv` file. In XLIFF, `<x id="1"/>` is reported as `<x-1>`. The script also finds some grammar mistakes, but far from all. Read every warning; some are false alarms. Then reread your Macedonian without the English and rewrite what sounds translated.
6. **Report** the strings whose meaning you guessed, the terms you invented because the glossary has none, and the places where you left the glossary. Do not say that a native speaker checked the text, unless one did. Suggest that one does.

## Rules

Basic grammar and spelling are not explained here. These are the points where models go wrong in tests, or where this guide has made a choice.

| Element | Form | Example |
|---|---|---|
| Button, menu command | singular imperative | Создај албум |
| Title of a task | verbal noun | Создавање албум |
| Switch, checkbox | imperative of the lasting action, or a noun | Прикажувај скриени датотеки |
| Switch "Enable X" | Овозможи X, not Вклучи | Овозможи автоматски резервни копии |
| Message, hint | вие, in lower case | Внесете име |
| Short question | Да се…? | Да се избрише албумот? |
| Error | impersonal, never „Не можам“ | Не може да се отвори датотеката. / Не успеа прикачувањето. |
| Status without a noun | neuter | Завршено |
| Filter or group of several things | plural | Активни |

**Shorter than the English**
- Leave out „ваш“ when the owner is clear: „Внесете ја лозинката“.
- Leave out "please", "sorry", "successfully" and exclamation marks: „Промените се зачувани“.
- "This action cannot be undone": „Ова дејство е неповратно“, not „не може да се врати“.
- End the text as the English ends. Do not add a full stop.

**Article and pronouns**
- An English button drops the article. If it acts on the one thing on the screen, Macedonian needs it: „Избриши **го** албум**от**“. A new or any thing goes without: „Создај албум“.
- An indirect object is doubled too: „Дај **му** пристап на корисникот“, „На Ана **ѝ** испративме порака“.
- Put a noun before a placeholder, because its gender is unknown: „Датотеката „{name}“ е избришана“. For a person use a form without gender: „{name} се приклучи“.
- After "always", "automatically" and similar words the verb is imperfective: „Секогаш прикажувај“.

**Plurals.** Macedonian has only `one` and `other`. `one` is also 21, 31 and 101, so it must print the number, even when the English has a fixed 1. A text without a number goes in `=1`, and `one` is still needed: `{days, plural, =1 {вчера} one {пред # ден} other {пред # дена}}`. The verb and everything else that agrees goes inside the branches:
`{count, plural, one {Избришана е # датотека} other {Избришани се # датотеки}}`
Without plural support, put the number after a colon: „Избрани датотеки: {count}“, not „датотека(и)“. In gettext: `nplurals=2; plural=(n%10==1 && n%100!=11) ? 0 : 1;`

**Characters**
- сѐ and ѝ with the Cyrillic letters U+0450 and U+045D, not the Latin è and ì.
- „ and “ for quotation marks, … for the ellipsis, – with spaces for the dash (not —).
- A hyphen between an abbreviation and its noun: PIN-код, URL-адреса, JSON-датотека, API-клуч. The article goes on the noun: PIN-кодот, never PIN-от.
- 55 % and 10 MB with a space; 3,2; 1.234; but „верзија 2.5“; dates as 8.9.2026 or 8 септември 2026.

**Words**
- No English in Cyrillic when there is a Macedonian word: „таблата со исечоци“, not „клипбордот“; „картичка“, not „таб“.
- False friends: eventually is „на крајот“, not „евентуално“ (possibly).
- Administrators know the English term. Where the Macedonian one is new or disputed, give the English once in brackets: „атрибут (claim)“. Do not do that in texts for everybody.

**Long texts** (help pages, release notes, policies)
- Everything that speaks to the reader is in the вие form, also headings and steps: „Отворете“, not „Отвори“. A heading of a task can be a verbal noun: „Враќање на белешките“.
- Names of buttons and menus stay in the form that the app uses: „Допрете **Зачувај**“.
- Translate paragraph by paragraph, but join, split and turn round sentences when that reads better. Do not keep an English comma after an opening phrase: „На некои телефони копчето е долу“.
- Keep the number of paragraphs, list items and table rows, or `check.py` refuses the files.

## Files

- `references/terms.tsv`: the term table that `terms.py` reads.
- `references/verbs.tsv`: the forms of verbs that `check.py` reads.
- The reasons, sources and rejected words of each term: https://github.com/martinkozle/macedonian-software-translation/blob/main/dist/GLOSSARY.md. Fetch it only if someone asks why a word was chosen; it is large.

AI agents wrote the glossary and the rules, and a person has read only a part of them. They are not an official standard.
