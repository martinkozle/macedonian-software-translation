---
name: macedonian-software-translation
description: Translate software text from English into Macedonian (mk), or review an existing Macedonian translation. Use for app and website strings, locale files (JSON, ARB, PO, XLIFF, strings.xml), buttons, menus, error messages, notifications, store texts and product documentation. Contains a glossary of about 500 terms with the words to avoid, rules for button and title forms, plurals, placeholders and punctuation, and a script that finds common mistakes.
license: CC0-1.0 for the texts and data, MIT for scripts/
---

# Translating software into Macedonian

You probably know Macedonian less well than it seems: models mix in Serbian and Bulgarian words, invent terms, and use one form for buttons and titles. This skill holds the terms and the rules that prevent that. The scripts need only Python 3.9 or later. The paths below are relative to this folder; from your project, give the full path to the script. On Windows use `py` instead of `python3`.

## Steps

1. **Look at what the project already has.** Existing Macedonian texts, a glossary or a style guide win over this skill. If the project always uses another correct word, use that word and say so at the end.
2. **Get the terms** that occur in your texts, in batches of up to about 100 strings:
   ```sh
   python3 scripts/terms.py --file en.json      # also .arb, .po, .xlf, .xliff, Android .xml, or plain text
   python3 scripts/terms.py "Sign in to continue" "Trash is empty"
   ```
   `never` lists words not to use for that meaning; the same word can be right for another one. If an English word has several rows, choose by part of speech and `sense`. Read `note`: it has the exceptions. A word without a row is not in the glossary.
3. **Find out where each string appears** when the English is short. "Archive" is a command or a noun, "Empty" a command or a state. Read the key name, the comment and the code. If you cannot tell, note it for step 6.
4. **Translate** with the rules below. For anything they do not answer, read the matching section of [references/STYLE.md](references/STYLE.md).
5. **Check**, correct, and check again until no error is left:
   ```sh
   python3 scripts/check.py en.json mk.json     # two files, English first: JSON, ARB, Android strings.xml
   python3 scripts/check.py mk.po               # one file: .po, .xlf, .xliff, or .tsv with English<tab>Macedonian
   ```
   For other formats, write the pairs to a `.tsv` file. In XLIFF, `<x id="1"/>` is reported as `<x-1>`. Read every warning; some are false alarms. Then reread your Macedonian without the English and rewrite what sounds translated.
6. **Report** the strings whose meaning you guessed, the terms you invented because the glossary has none, and the places where you left the glossary. Do not say that a native speaker checked the text, unless one did. Suggest that one does.

## Rules that matter most

**Who speaks.** The app says вие to the user, in lower case: „Внесете ја лозинката“. Commands to the app are singular: „Зачувај“. The app never says јас: „Не може да се отвори датотеката“, not „Не можам“.

| Element | Form | Example |
|---|---|---|
| Button, menu command | singular imperative | Создај албум |
| Title of a task | verbal noun | Создавање албум |
| Title of a collection | plural noun | Преземања |
| Switch, checkbox | imperative of the lasting action, or a noun | Прикажувај скриени датотеки |
| Switch "Enable X" | Овозможи X | Овозможи автоматски резервни копии |
| Hint, instruction | вие form | Внесете име |
| Progress | Се + verb | Се прикачува… |
| Status without a noun | neuter | Завршено |
| Short question | Да се…? | Да се избрише албумот? |
| Long question | Дали… | Дали сте сигурни дека сакате да го избришете албумот? |
| Error | full sentence | Не може да се зачува датотеката. / Не успеа прикачувањето. |

**Grammar**
- A definite object is doubled: „Избриши **ја** датотеката“, „Избриши **ги** сликите“. An indefinite one is not: „Избриши датотека“.
- One finished action is perfective (преземи, избриши); a lasting or forbidden one is imperfective („Не затворајте го прозорецот“).
- Do not show the user's gender: „Најавени сте“, not „Најавен си“.
- Put a noun before a placeholder: „Датотеката „{name}“ е избришана“.
- Do not chain nouns as in English: „Кориснички поставки“, not „Корисник поставки“.

**Plurals.** Macedonian has only `one` and `other`. `one` is also 21, 31 and 101, so it must print the number. A text without a number goes in `=1`, and `one` is still needed: `{days, plural, =1 {вчера} one {пред # ден} other {пред # дена}}`. Everything that agrees goes inside the branches:
`{count, plural, one {Избришана е # датотека} other {Избришани се # датотеки}}`
After a number: 5 дена, 5 часа, but 5 албуми. If the string has no plural support: „Датотеки: {count}“. In gettext: `nplurals=2; plural=(n%10==1 && n%100!=11) ? 0 : 1;`

**Letters and punctuation**
- „ and “ for quotation marks, … for the ellipsis, – with spaces for the dash.
- сѐ, нѐ and ѝ with the Cyrillic letters U+0450 and U+045D. No Latin letters inside Cyrillic words.
- Only the first word of a title or button has a capital letter.
- PIN-код, URL-адреса, JSON-датотека; with the article PIN-кодот, never PIN-от. Product names stay as they are.
- Do not change placeholders, tags, keys, commands and file names.
- Leave out "please" and most exclamation marks.

**Common mistakes:** додај, not додади. преземи, not превземи. поддршка, not подршка. сѐ уште, not сеуште. не може, not неможе. кој било, not било кој. „Имајте предвид“, not „во предвид“. кратенка, not пречица. поставки, not подесувања.

**Administrators** know the English term. Where the Macedonian one is new or disputed, give the English once in brackets: „атрибут (claim)“. Do not do that in texts for everybody.

## Files

- [references/STYLE.md](references/STYLE.md): all rules with reasons, sentence patterns, dates and numbers, false friends. About 400 lines; read the section you need.
- `references/terms.tsv`: the term table that `terms.py` reads.
- The reasons, sources and rejected words of each term: https://github.com/martinkozle/macedonian-software-translation/blob/main/dist/GLOSSARY.md. Fetch it only if someone asks why a word was chosen; it is large.

AI agents wrote the glossary and the rules, and a person has read only a part of them. They are not an official standard.
