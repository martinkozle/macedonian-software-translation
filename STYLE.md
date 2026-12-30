# Style guide for Macedonian software text

AI agents researched and wrote this guide; a person has read only a part of it.

The full rules for translating apps from English to Macedonian, for language models and for looking things up. Some are obvious to a native speaker; they are here because a model can get them wrong. People should start with the short handbook, `GUIDE.md`. The words are in `terms/`; this guide covers everything around them.

Every rule has the same parts: the rule, the reason, a bad and a good example, and the source. Names in `code` are keys in `sources.yaml`. **Judgement** means that no source states the rule; it is a choice made here and open to argument. Counts come from text written before December 2022, counted on 2026-12-28 and 29 with regular expressions, so read them as a tendency. "Professional" means Google, Microsoft, Mozilla and the 2009 government dictionary. [Evidence](#evidence) says why the later text is left out.

If your project has its own style guide, that one wins. Consistency inside one app matters more than any single rule here.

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

## Readers

Think of who sees the string before you choose the words.

- **Everybody** (albums, sharing, settings, messages to the user). Write in the normal vocabulary of Macedonian computing: метаподатоци, автентикација, биометриска автентикација, кеш, крајна точка, оддалечен, само за читање. Do not replace a standard term with an everyday paraphrase; it hides what the setting is called everywhere else. (This is the maintainer's opinion, not a rule from a source.)
  - The sentence around the term must be clear: natural word order, no English where a Macedonian term is established, no translator's jargon.
  - ❌ Bad: Enable-ирај го remote пристапот / Овозможување на пристап од далеку до работите
  - ✅ Good: Овозможи далечински пристап
- **Administrators** (server settings, logs, sign-in providers). They know the English term and will search for it. Where a Macedonian term is new or disputed, put the English in brackets at the first mention on a page, and use the Macedonian alone after that. Macedonian theses do the same: „ингеренции (engl. credentials)“.
  - ❌ Bad: Role claim кај корисникот
  - ✅ Good: Атрибут за улогата (role claim)
- **Errors** lie between the two. Judge by who can do something about it: a wrong password is for everybody, a failed migration is for the administrator.
- Source: judgement; the brackets follow `academic`, for example Гаврилов 2017.

## Sentence patterns

Use these first. Most messages in an app are one of them.

| English | Macedonian | Notes |
|---|---|---|
| Delete album? | Да се избрише албумот? | Short question in a title: Да се + verb |
| Are you sure you want to delete this album? | Дали сте сигурни дека сакате да го избришете албумов? | Longer question. The ending -ов means "this one here"; see 7.4. „овој албум“ says the same more formally |
| Do you want to save the changes? | Дали сакате да ги зачувате промените? | |
| This action cannot be undone. | Ова дејство е неповратно. | „Не може да се врати“ beside a deletion can be read as "it cannot be restored" |
| Unable to open the file | Не може да се отвори датотеката | Also for "cannot", "can't" and "could not". Plural: Не може да се отворат датотеките |
| You cannot delete this folder. | Не можете да ја избришете оваа папка. | Use this when the user lacks the right or the option |
| Failed to upload the file | Не успеа прикачувањето на датотеката | Не успеа + verbal noun |
| Upload failed | Прикачувањето не успеа | Status label alone: Неуспешно |
| Error while saving | Грешка при зачувувањето | Грешка при + verbal noun |
| An error occurred. | Настана грешка. | |
| Something went wrong. | Нешто не е во ред. | |
| Try again | Обиди се повторно (button), Обидете се повторно (message) | |
| Loading… | Се вчитува… | Plural with a plural noun: Се вчитуваат сликите… |
| Uploading 3 files | Се прикачуваат 3 датотеки | |
| Album created | Албумот е создаден | The result, without „успешно“ |
| Changes saved successfully | Промените се зачувани | |
| No results | Нема резултати | |
| No albums yet | Сѐ уште нема албуми | Follow with one step: Создајте го првиот албум. |
| Album not found | Албумот не е пронајден | |
| Please enter your password. | Внесете ја лозинката. | "Please" is dropped |
| {count} items selected | {count, plural, one {Избрана е # ставка} other {Избрани се # ставки}} | The verb goes inside the branches |
| Page 3 of 10 | Страница 3 од 10 | |
| Learn more | Дознајте повеќе | |

Why these forms:

- **Да се…?** opens 45 of 51 professional questions that start with verbs such as delete, remove and discard, all 45 from Google. It does not ask who will do it, and it stays short.
- **Дали сте сигурни** is in 311 strings from 29 projects; **Дали сигурно сакате** is in 69 from 10, and Google uses the two about equally. Both are correct. Pick one per product.
- **Не може да се** opens 232 of 296 professional strings that begin with "cannot", "could not" or "unable to". „Не можам“ is the more frequent form in community text (2,036 strings in 25 projects), but a program that says it speaks as a person.
- **Не успеа + verbal noun** is also in `microsoft-style-guide`; preferring it is a judgement. „Не успеа да се…“ is common, but with a plural subject it needs agreement (датотеките не успеаја да се…), which breaks with placeholders. With a verbal noun the subject is always one neuter noun, so „Не успеа прикачувањето на {count} датотеки“ is always right.
- **Настана грешка** and **Се појави грешка** are equally common: 124 and 121 strings. Настана leads in professional text, 24 to 4.

## 1. Who speaks to whom

### 1.1 Commands are in the singular imperative

A button, a menu command or a link that starts an action is an order from the user to the computer.

- Why: the user is the one giving the order, and people do not address a machine formally. It is also the shortest form.
- ❌ Bad: Зачувајте, Зачувување, Да се зачува
- ✅ Good: Зачувај, Избриши, Сподели линк
- Source: `foss-rules-2004`, `microsoft-style-guide`. Google agrees for one-word buttons and mixes the two on longer labels.

### 1.2 Sentences address the user as вие, in lower case

- Why: вие is the neutral form for a stranger of any age. Lower case, because a screen speaks to everybody and not to one named person.
- ❌ Bad: Дали сакаш да ја избришеш датотеката? / Вашата лозинка е променета, а Вие сте одјавени.
- ✅ Good: Дали сакате да ја избришете датотеката? / Лозинката е променета и сте одјавени.
- Source: `microsoft-style-guide`. The orthography (`pravopis-2017`, rule 57) asks for a capital when writing to one person, with a letter as its example. A reader may cite it; the answer is that an app is not a letter. In a personal email to one named user, the capital is right.

### 1.3 Leave out вие and ваш when nothing is lost

- Why: the verb ending already says who. English needs "your"; Macedonian uses the article.
- ❌ Bad: Внесете ја вашата лозинка за да ја отворите вашата сметка.
- ✅ Good: Внесете ја лозинката за да ја отворите сметката.
- Keep ваш when the owner matters: „Другите не можат да ги видат вашите албуми.“
- Source: `microsoft-style-guide`

### 1.4 The app does not say јас

- Why: a program is not a person. A form without a speaker is also shorter.
- ❌ Bad: Не можам да ја најдам датотеката. / Вчитувам…
- ✅ Good: Датотеката не е пронајдена. / Се вчитува…
- Source: judgement, from the difference between older (GNOME, KDE) and newer projects

## 2. Form by element

| Element | Form | Example |
|---|---|---|
| Button, menu command | singular imperative | Создај албум |
| Page or window title for a task | verbal noun | Создавање албум |
| Page title for a collection | plural noun | Преземања, Сметки |
| Section of settings | noun or neuter adjective | Изглед, Општо, Напредно |
| Checkbox or switch | imperative of the lasting action, or a noun | Прикажувај скриени датотеки; Темна тема |
| Field name | noun, no colon unless the source has one | Име на датотеката |
| Hint inside a field | вие form or an example | Внесете име; ime@example.com |
| Progress | Се + verb | Се прикачува… |
| Status | adjective, neuter without a noun | Завршено |
| Confirmation title | Да се…? | Да се испразни корпата? |
| Error, notification | full sentence | Прикачувањето не успеа. |

### 2.1 Titles use the verbal noun, buttons the imperative

- Why: Macedonian has no infinitive. English "Create album" is one form for two jobs; Macedonian needs a choice. Look at where the string is used.
- ❌ Bad: title „Управувај со корисници“
- ✅ Good: title „Управување со корисници“, button „Додај корисник“
- Source: `foss-rules-2004` for window titles; for page headings a judgement backed by practice

### 2.2 A button repeats the verb of its question

- Why: the user can answer without reading the text again.
- ❌ Bad: Да се избрише албумот? — Во ред / Откажи
- ✅ Good: Да се избрише албумот? — Избриши / Откажи
- Do this only when the English has the verb too. Do not change the meaning of a button on your own.
- Source: judgement

## 3. Verb aspect

### 3.1 One action: perfective. Lasting or repeated action: imperfective

- Why: aspect is where a translation most quickly sounds foreign. „Избриши“ deletes once; „бриши“ deletes again and again.
- ❌ Bad: button „Бриши“, setting „Секогаш прикажи скриени датотеки“
- ✅ Good: button „Избриши“, setting „Секогаш прикажувај скриени датотеки“
- Source: judgement on the basis of practice. After "Always", 53 of 67 professional strings with a common verb have the imperfective and 6 the perfective.

### 3.2 A prohibition takes the imperfective

- Why: Macedonian forbids with не + imperfective imperative. A perfective one is ungrammatical here.
- ❌ Bad: Не затворете го прозорецот. / Не прикажи повторно
- ✅ Good: Не затворајте го прозорецот. / Не прикажувај повторно
- Source: `friedman`

### 3.3 Prefer a verb to a chain of verbal nouns

- Why: English stacks nouns. Two or more -ње in a row are hard to read.
- ❌ Bad: Овозможување на автоматско бришење на датотеки по преземање
- ✅ Good: Автоматски бриши ги датотеките откако ќе се преземат
- Source: judgement

## 4. Capital letters

### 4.1 Only the first word gets a capital

- Why: Macedonian does not have title case. Proper names keep their capital.
- ❌ Bad: Затвори Ги Сите Датотеки
- ✅ Good: Затвори ги сите датотеки
- Source: `microsoft-style-guide`, `pravopis-2017` (rule 55), `foss-rules-2004`

### 4.2 Months, days and languages are in lower case

- ❌ Bad: 15 Септември, на Македонски јазик
- ✅ Good: 15 септември, на македонски јазик
- Why: they are common words in Macedonian, not proper names.
- Source: `pravopis-2017`, `cldr`

### 4.3 No full stop after a title, button or label

- Why: a stop closes a sentence, and these are not sentences. Messages keep theirs if the English has one.
- ❌ Bad: Поставки.
- ✅ Good: Поставки
- Source: `pravopis-2017` (rule 218)

## 5. Plurals and counts

### 5.1 Two categories, and `one` is not only 1

- Rule: ICU and gettext have `one` and `other`. `one` covers 1, 21, 31, 101 and so on, but not 11 or 111. Always write `#` or the placeholder in the `one` branch, never the digit 1 or „еден“.
- Why: with a fixed "1", 21 files would be shown as "1 датотека".
- ❌ Bad: `{count, plural, one {1 датотека} other {# датотеки}}`
- ✅ Good: `{count, plural, one {# датотека} other {# датотеки}}`
- For a special text at exactly one, add `=1 {…}`. Do not add `few` or `many`; Macedonian does not have them.
- Source: `cldr`

### 5.2 Everything that agrees goes inside the branches

- Why: verb, participle and adjective all change with the number.
- ❌ Bad: `Избришани се {count, plural, one {# датотека} other {# датотеки}}`
- ✅ Good: `{count, plural, one {Избришана е # датотека} other {Избришани се # датотеки}}`
- Source: `cldr` categories; the wording is a judgement

### 5.3 After a number: дена and часа, otherwise the normal plural

- Rule: ден and час take the counted plural in -а: 5 дена, 5 часа. For other masculine nouns use the normal plural: # албуми, # корисници, # месеци. In fixed text with два or неколку, use the counted form: два албума, неколку клуча.
- Why: school grammar allows the counted form for every masculine noun that ends in a consonant. Real text uses it for ден and час nearly always, and hardly ever for longer or borrowed nouns.
- ❌ Bad: 5 денови, 24 часови
- ✅ Good: 5 дена, 24 часа, 5 албуми
- Source: `cldr`, `friedman`. Divided: a strict proofreader may ask for „5 албума“ (`makedonskijazik-mk`), and that is not wrong.

### 5.4 When the string has no plural support

- Rule: put the number after a colon.
- ❌ Bad: {count} датотека/и
- ✅ Good: Датотеки: {count}
- Why: it is correct for every number.
- Source: judgement

## 6. Gender and agreement

### 6.1 Do not guess the user's gender

- Why: the app does not know it. Forms with вие take a plural participle, which has no gender.
- ❌ Bad: Најавен си. / Дали си сигурен?
- ✅ Good: Најавени сте. / Дали сте сигурни?
- For another person, choose a form without a participle: not „{name} се приклучил/а“ but „{name} се приклучи“.
- Source: judgement; it follows from rule 1.2

### 6.2 Adjectives and participles: how to choose the form

Go through this list and stop at the first line that fits.

1. **The noun is in the same string.** Agree with it: Непозната грешка, Нова папка.
2. **The noun is visible next to the string**, as a field name, column title or section title. Agree with that noun: under Тема: Темна; in the column Статус: Активен.
3. **The string names several items**, such as a filter or a group title. Use the plural: Активни, Други, Избрани.
4. **The string stands for a hidden noun that is always the same.** Agree with that noun: Растечки, because it means растечки редослед.
5. **No noun, or you do not know.** Use the neuter singular: Овозможено, Непознато, Завршено, Ново.

- Why the neuter: it is the form for "something" and for a whole situation, so it is not wrong beside any noun. Masculine or feminine tells the reader that a certain noun was meant.
- ❌ Bad: Непозната as a general status (which noun is feminine?)
- ✅ Good: Непознато
- Before you choose, search the code or ask where the string appears. One English "Active" used in two places may need two Macedonian strings; ask the developer to split it.
- Source: judgement. Practice: for a bare "Enabled" or "Disabled", 54 of 80 strings are neuter; for a bare "Unknown", 43 of 73.

### 6.3 Put a noun before a placeholder

- Why: you cannot know the gender or number of what will be inserted, and a name cannot take the article.
- ❌ Bad: {name} е избришан
- ✅ Good: Датотеката „{name}“ е избришана / Избришано: {name}
- Source: judgement

## 7. Article and doubled object

### 7.1 A definite object is doubled with го, ја or ги

- Why: it is obligatory in Macedonian. Leaving it out is the clearest sign of a word-for-word translation.
- ❌ Bad: Избриши албумот. Зачувај промените.
- ✅ Good: Избриши го албумот. Зачувај ги промените.
- го for masculine and neuter, ја for feminine, ги for plural.
- Source: `friedman`, `microsoft-style-guide`

### 7.2 An indefinite object is not doubled

- ❌ Bad: Додај ја слика
- ✅ Good: Додај слика
- Why: the short pronoun points to something known.
- Source: `friedman`

### 7.3 Choose the article by what the user sees

- Rule: one known thing takes the article (Избриши го албумот on the page of that album). Any item of a kind goes without it (Создај албум, Додај датотеки).
- Why: English buttons drop the article, so "Delete album" does not say which is meant.
- ❌ Bad: Создај го албумот, when no album exists yet
- ✅ Good: Создај албум
- Source: judgement

### 7.4 Three articles: албумот, албумов, албумон

- Rule: use -от, -та, -то, -те by default. -ов, -ва, -во, -ве points to what is here, in front of the user or belonging to the speaker; -он, -на, -но, -не to what is far away, and an app hardly ever needs it.
- After овој, оваа, ова, овие the noun takes no article.
- With an adjective the article goes on the first word: новиот албум, not нов албумот.
- Why: „уредов“ says "this device" in one word. But -ов on a thing that is not on the screen sends the reader looking for it.
- ❌ Bad: Избриши го овој албумов / Последнава резервна копија беше направена во друг уред
- ✅ Good: Избриши го овој албум / Избриши го албумов / Зачувано на уредов
- Source: `friedman`

### 7.5 Order of the short pronouns

- Rule: before a normal verb the order is не – ќе – сум/си/сме/сте – му/ѝ/им – го/ја/ги – verb. Nothing comes between the pronoun and the verb. After an imperative they follow it, in the same order: му го.
- ❌ Bad: Испрати го му линкот / Корисникот ја веќе прифати поканата / Го избриши албумот
- ✅ Good: Испрати му го линкот / Корисникот веќе ја прифати поканата / Избриши го албумот
- Why: the order is fixed; any other one is not Macedonian.
- Source: `friedman`

### 7.6 An indirect object is always doubled

- Rule: a noun with на that receives something needs му, ѝ or им as well, even when it is indefinite.
- ❌ Bad: Дај пристап на корисникот. / Испративме порака на Ана.
- ✅ Good: Дај му пристап на корисникот. / На Ана ѝ испративме порака.
- With a name from a placeholder the gender is unknown. Choose a phrase without a receiver: Пристап за {name}.
- Source: `friedman`; the placeholder advice is a judgement

## 8. Punctuation and special letters

### 8.1 Quotation marks are „ and “

- Characters: U+201E at the start, U+201C at the end. Not ", not ”.
- ❌ Bad: Папката "Слики" е празна.
- ✅ Good: Папката „Слики“ е празна.
- Why: these are the Macedonian marks. In JSON they also need no escape.
- Source: `pravopis-2017` (rule 293), `cldr`

### 8.2 One character for the ellipsis, a spaced short dash

- ❌ Bad: Се вчитува ... / Готово—затворете го прозорецот
- ✅ Good: Се вчитува… / Готово – затворете го прозорецот
- Why: one character cannot be split over two lines or typed with a wrong number of dots. The long dash is not used in Macedonian.
- Source: `microsoft-style-guide` for the dash; the ellipsis character is a judgement

### 8.3 сѐ, нѐ and ѝ carry an accent

- Rule: сѐ (everything, still), нѐ (us) and ѝ (to her) are different words from се, не and и. Type the Cyrillic letters U+0450 and U+045D, not the Latin è and ì.
- ❌ Bad: Избери се / Избери сè with a Latin è
- ✅ Good: Избери сѐ
- Why: without the accent the meaning changes. With the Latin letter the word looks right, but search does not find it.
- Source: `pravopis-2017` (rule 325) for the accent; the choice of character is a judgement. `scripts/validate.py` finds the Latin letters.

### 8.4 Commas before дека, што and ако

- Rule: no comma when the main clause comes first and the other one follows with дека, да, дали, кога, за да or бидејќи. For ако in second place the orthography has examples with and without a comma (rule 257 в and м); leave it out in short sentences. When the order is turned round, a comma follows the dependent clause.
- што and кој take no comma when the clause says which one is meant, and commas when it only adds something about a known thing.
- а, но, ама and туку take a comma before them. A repeated или … или does not.
- ❌ Bad: Проверете, дека лозинката е точна. / Ако ја избришете датотеката не може да се врати. / Датотеките, што ги избравте, се избришани.
- ✅ Good: Проверете дека лозинката е точна. / Ако ја избришете датотеката, не може да се врати. / Датотеките што ги избравте се избришани.
- Why: English and Serbian habits put commas in other places.
- Source: `pravopis-2017` (rule 257); the choice for ако is a judgement. Some checklists ask for a comma before every што; the orthography does not.

## 9. What stays in English

### 9.1 Acronyms and formats stay in Latin script, with a hyphen before a noun

- ❌ Bad: ПИН код, УРЛ, JSON датотека, PIN-от
- ✅ Good: PIN-код, URL-адреса, JSON-датотека, PIN-кодот
- Why: users see these names in Latin script everywhere else. An acronym does not take endings well, so give it a noun and put the article there.
- The hyphen is for an abbreviation or a format name. A brand that works like an adjective stands apart: Wi-Fi мрежа, Bluetooth уред.
- English labels in capitals (SAVE, OR) become normal sentence case: Зачувај, или.
- Source: the hyphen is in `pravopis-2017` (rule 124); the exception for brands and the advice on capitals are judgements. For brands the orthography asks for a hyphen too (rule 119, ворд-документ); usage in software has none. The script is divided: the orthography and Microsoft prefer Cyrillic and the orthography permits Latin; Google and `foss-rules-2004` use Latin.

### 9.2 Product names are not translated, transcribed or inflected

- ❌ Bad: Фајрфокс, во Firefox-от
- ✅ Good: во Firefox / во прелистувачот Firefox
- Why: a name must match what the user searches for.
- Source: `foss-rules-2004`; the noun in front is a judgement

### 9.3 Do not touch code

- Rule: placeholders, tags, keys, file names, commands and setting values stay exactly as they are. You may move a placeholder inside the sentence.
- ❌ Bad: {број} датотеки, <б>Внимание</б>
- ✅ Good: {count} датотеки, <b>Внимание</b>
- Why: a changed placeholder breaks the app.
- Source: judgement

## 10. Translate, adapt or keep

Take the first line that fits.

1. An established Macedonian word: датотека, лозинка, известување.
2. A Macedonian word whose meaning has grown in the same way as the English one: прозорец, копче, корпа.
3. An international word with regular Macedonian forms: сервер, албум, профил, метаподатоци.
4. A new Macedonian term built from known words, with the English in brackets for administrators: трага на повиците (stack trace).
5. English in Latin script, for acronyms, names and terms that only experts read: webhook, OAuth.

- Why: a reader should be able to learn the term here and recognise it elsewhere. An invented word that nobody uses helps no one, and neither does a paraphrase that changes from app to app.
- Avoid English written in Cyrillic when a Macedonian word exists: апдејт, клипборд, фидбек.
- ❌ Bad: Аплоудирај ги фајловите во клаудот
- ✅ Good: Прикачи ги датотеките во облакот
- Source: judgement; `mozilla-style-guide` asks for standard language without slang

## 11. "Please", "Sorry" and other politeness

- Rule: leave them out. Keep an apology only when the app has caused real trouble, such as lost data.
- Why: вие and the polite imperative are already courteous. „Ве молиме“ in every message is long and sounds like an official letter.
- ❌ Bad: Ве молиме почекајте. / Жал ни е, датотеката не постои.
- ✅ Good: Почекајте… / Датотеката не постои.
- Source: `microsoft-style-guide`. Professional practice agrees: 7 of 393 strings with "please" have „молиме“. Older community text uses it often.

Do not add exclamation marks that the English does not have, and drop most of those it has.

## 12. Dates, numbers and units

- Rule: let the app format them for the locale `mk`. When you must type them, use the forms below.
- Why: the formatter knows the locale, and a hand-made format breaks with other settings.

| What | Bad | Good | Source |
|---|---|---|---|
| Decimal sign | 3.2 | 3,2 | `pravopis-2017` (rule 315), `cldr` |
| Thousands | 1,234 | 1.234 | `cldr`; the orthography also has a space |
| Percent | 55% | 55 % (no-break space) | `pravopis-2017`, `cldr` |
| Unit | 10MB | 10 MB | judgement, by analogy with percent |
| Short date | 09/08/2026 | 8.9.2026 г. | `pravopis-2017` (rule 314), `cldr` |
| Long date | Септември 8, 2026 | 8 септември 2026 г. | `pravopis-2017`, `cldr` |
| Version | Верзија 4,2 | Верзија 4.2 | `microsoft-style-guide` |

## 13. Frequent mistakes

| Bad | Good | Why | Source |
|---|---|---|---|
| превземи, превземање | преземи, преземање | The verb is преземе, without в | `pravopis-2017` (rule 10) |
| додади, создади | додај, создај | The imperative of verbs in -даде is -дај | `drmj`, `friedman` |
| било кој, било што | кој било, што било | The pronoun comes first | `pravopis-2017` (rule 180) |
| сеуште, се уште | сѐ уште | Two words and an accent | `pravopis-2017` (rules 198 and 325) |
| подршка, подржува | поддршка, поддржува | под + држи, so two д | word formation |
| земе во предвид | земе предвид | предвид is an adverb, written as one word | `pravopis-2017` (rule 194) |
| неможе, неуспеа | не може, не успеа | Не is written apart from a verb | `pravopis-2017` (rule 189); practice: „неможе“ is in 326 strings, 2 of them professional |
| Ова акција | Ова дејство / Оваа акција | Agreement | judgement |
| све, пречица, подешавања, обавештење | сѐ, кратенка, поставки, известување | Serbian; none has an entry in the dictionary | `drmj` |
| уклучи, сачувува, следечки | вклучи, зачувува, следен | Serbian or a mix; no entry in the dictionary | `drmj` |
| тачно, уствари, вечерас | точно, всушност, вечерва | Serbian; no entry in the dictionary | `drmj` |
| да ли, сутра | дали, утре | Serbian | judgement |
| Корисник подесувања | Кориснички поставки / Поставки на корисникот | English noun before noun | judgement; the KDE translation rules of 2008 warn against English order too |
| бидете сигурни дека | проверете дали | "Make sure" word for word | judgement |
| Вклучи on a button that enables a feature | Овозможи | Вклучи is "turn on" | see `terms/actions.yaml` |
| Празно on a button "Empty" | Испразни | An English adjective and verb look the same | judgement |

False friends: words that look like the English one and mean something else.

| English | Bad | Good | Why | Source |
|---|---|---|---|---|
| actual size | актуелна големина | вистинска големина | актуелен is "current, topical" | `drmj` |
| eventually | евентуално | на крајот, по некое време | евентуално is "possibly" | `drmj` |
| magazine | магацин | списание | магацин is a warehouse | `drmj` |
| concurrency | конкуренција | истовременост | конкуренција is business competition | judgement |

Letters that look alike: a Latin a, e, o, p, c, x or j inside a Cyrillic word cannot be seen, and search does not find the word. Check the finished text with a script.

## 14. How a term is decided and changed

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
