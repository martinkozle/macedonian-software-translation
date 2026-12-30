# Translating an interface into Macedonian: a short handbook

[Македонски](GUIDE.mk.md)

A handbook for translating apps and websites from English into Macedonian. It starts with common mistakes in published translations. Then come the forms for buttons, titles and messages, plurals, punctuation and ten disputed terms.

More detailed rules are in [STYLE.md](skills/macedonian-software-translation/references/STYLE.md), and all the terms are in [dist/GLOSSARY.md](dist/GLOSSARY.md). If the project you work on has its own rules, follow those.

❌ is wrong, ✅ is right. Sources are in square brackets, with a list at the end. **[judgement]** means that we found no source and the rule is our choice.

AI agents wrote this handbook.

## 1. Common mistakes

We searched the translations of 52 software projects, published before December 2022. The last column says in how many of them the mistake occurs.

| ❌ | ✅ | Why | Projects |
|---|---|---|---|
| Додади, Создади | Додај, Создај | The imperative is formed as in „дај“ and „продај“ [drmj, friedman] | 29 |
| било кој, било што | кој било, што било | The pronoun comes first [pravopis-2017, rule 180] | 26 |
| PIN код, URL адреса | PIN-код, URL-адреса | A hyphen stands between an abbreviation and its noun [pravopis-2017, rule 124] | 26 |
| сеуште, се уште | сѐ уште | Two words and an accent [pravopis-2017, rules 198 and 325] | 22 |
| подршка, подржува | поддршка, поддржува | под + држи, so there are two „д“ | 19 |
| PIN-от, URL-то | PIN-кодот, URL-адресата | Abbreviations do not inflect, so the article goes on the noun [judgement, from pravopis-2017, rule 338] | 19 |
| неможе, неуспеа | не може, не успеа | „Не“ is a separate word before a verb [pravopis-2017, rule 189] | 16 |
| превземи, превземање | преземи, преземање | The verb is „преземе“, without „в“ [pravopis-2017, rule 10] | 15 |
| 5 денови, 24 часови | 5 дена, 24 часа | After a number these two nouns take the counted plural [cldr; for „ден“ also friedman] | 10 |
| земе во предвид, имајте во предвид | земе предвид, имајте предвид | „Предвид“ is an adverb, written as one word [pravopis-2017, rule 194] | 9 |

### Latin letters in Cyrillic text

- „Непознатo“ with a Latin "o" looks the same as „Непознато“, but search does not find it. Google's translations have this mistake too. You will not notice it by reading, so check the text with a script.
- „Сѐ“ is often typed with a Latin "è". The Cyrillic letters are U+0450 (ѐ) and U+045D (ѝ). [foss-rules-2004]

### Similar words with different meanings

| English | ❌ | ✅ | Why |
|---|---|---|---|
| actual size | актуелна големина | вистинска големина | „Актуелен“ means "current" [drmj] |
| eventually | евентуално | на крајот, по некое време | „Евентуално“ means "possibly"; the dictionary explains it as „можеби“, although it gives "eventually" as the English word [drmj] |
| General (title) | Генерално | Општо | „Генерално“ means "mainly, in general" [judgement] |

## 2. Addressing the user

**Buttons are in the singular imperative.** With them the user gives the app a command. [foss-rules-2004, microsoft-style-guide]

- ❌ Зачувајте
- ❌ Зачувување
- ✅ Зачувај

**Sentences address the user with „вие“**, in lower case. [microsoft-style-guide]

- ❌ Дали Вие сакате да ја избришете датотеката?
- ✅ Дали сакате да ја избришете датотеката?

The orthography asks for a capital „Вие“ when you write to one person, as in a letter [pravopis-2017, rule 57]. The text in an app is meant for all its users, so we write „вие“ in lower case. [judgement]

**Leave out „вие“ and „ваш“ when it is clear who is meant.** [microsoft-style-guide]

- ❌ Внесете ја вашата лозинка.
- ✅ Внесете ја лозинката.
- ✅ Другите не можат да ги видат вашите албуми. (Without „вашите“ it is not clear whose they are.)

**The app does not say "I".** [judgement]

- ❌ Не можам да ја најдам датотеката.
- ✅ Датотеката не е пронајдена.

**"Please" is not translated.** Addressing the user with „вие“ is polite enough. [microsoft-style-guide]

- ❌ Ве молиме внесете ја лозинката.
- ✅ Внесете ја лозинката.

## 3. Forms for buttons, titles and messages

In English the same word often serves as a button, a title and a status. In Macedonian the forms differ.

| Element | Form | Example |
|---|---|---|
| Button, menu command | singular imperative | Создај албум |
| Title of a procedure | verbal noun | Управување со корисници |
| Title of a list or a settings section | noun or neuter adjective | Преземања; Општо |
| Switch | imperative of an imperfective verb, or a noun | Прикажувај скриени датотеки; Темна тема |
| Progress | „се“ + verb | Се вчитува… |
| Status without a noun | neuter | Овозможено |
| Status beside a visible noun | agrees with it | Статус: Активен |
| Short message after an action (toast) | the result, without „успешно“ | Албумот е создаден |
| Question before deleting | „Да се…?“ | Да се избрише албумот? |
| Error | „Не може да се…“ or „Не успеа“ + verbal noun | Не може да се отвори датотеката; Не успеа прикачувањето |

- If the English button repeats the verb of the question, repeat it in the translation: under „Да се избрише албумот?“ stand „Избриши“ and „Откажи“. If the button only says "OK", translate it as „Во ред“.
- Only the first word has a capital letter, also when English capitalises every word: „Затвори ги сите датотеки“. [pravopis-2017, rule 55; foss-rules-2004]
- No full stop after a button, title or label. [after pravopis-2017, rule 218 on titles]

The verbal noun in titles is from foss-rules-2004, and the forms for errors are from microsoft-style-guide. The rest is a judgement based on existing translations.

## 4. Numbers and plurals

Translation files for Macedonian have two forms, `one` and `other`. **`one` covers 1, 21, 31, 101 and so on, but not 11.** [cldr] So the number must stand in both branches. Otherwise 21 files are shown as „1 датотека“:

- ❌ `{count, plural, one {1 датотека} other {# датотеки}}`
- ✅ `{count, plural, one {# датотека} other {# датотеки}}`

Write everything that changes with the number in the branches:

- ❌ `Избришани се {count, plural, one {# ставка} other {# ставки}}`
- ✅ `{count, plural, one {Избришана е # ставка} other {Избришани се # ставки}}`

Other rules for numbers:

- If you want text without a number for exactly one item, add `=1`: `{count, plural, =1 {Избриши ја датотеката} one {Избриши # датотека} other {Избриши # датотеки}}`.
- Do not add `few` or `many`. Macedonian does not have them. [cldr]
- For masculine nouns, the counted plural is obligatory after „два“ and „неколку“: „два албума“, „неколку збора“, not „неколку зборови“. [friedman]
- Apart from „дена“ and „часа“, write the normal plural after a number in digits: „5 албуми“. A strict proofreader may ask for „5 албума“; that is not wrong either. [cldr, friedman, makedonskijazik-mk]
- If the string has no plural support, put the number at the end: „Датотеки: 21“. [judgement]

## 5. Placeholders and gender

The gender of what will appear in place of `{name}` is not known in advance. Put a noun before the placeholder, or choose a verb form without gender. [judgement]

- ❌ {name} е избришан
- ✅ Датотеката „{name}“ е избришана
- ❌ {name} се приклучил/а
- ✅ {name} се приклучи

## 6. Punctuation and Latin names

- **Quotation marks** are „ and “ (U+201E and U+201C), not " and ". [pravopis-2017, rule 293; cldr]
- **A comma follows a dependent clause that comes first:** „Ако ја избришете датотеката, не може да се врати.“ Translations often lack it. When the main clause comes first, there is usually none before „дека“, „да“, „дали“ and „бидејќи“: „Проверете дали лозинката е точна.“ For „ако“ in second place the orthography has examples with and without a comma. We leave it out in short sentences: „Јавете се ако ви треба помош.“ [pravopis-2017, rule 257; the choice for „ако“ is a judgement]
- **Abbreviations** are in Latin script here: „PIN-код“, „JSON-датотека“. The orthography prefers Cyrillic but permits Latin. [pravopis-2017, rule 124 and preface]
- **After a brand in Latin script** we write no hyphen: „Wi-Fi мрежа“, „Bluetooth уред“. The orthography asks for one with brands („ворд-документ“, rule 119); here we follow usage in software. [judgement]
- **Product names** are not translated and take no endings: „во прелистувачот Firefox“, not „во Firefox-от“. [foss-rules-2004, microsoft-style-guide; the noun in front is a judgement]
- **Decimal comma**, and a space before the percent sign: „3,2“ and „55 %“. [pravopis-2017, rule 315; cldr]

## 7. Ten disputed terms

The sources disagree on these terms. The arguments for and against are in [dist/GLOSSARY.md](dist/GLOSSARY.md).

| English | Our choice | Also used | Reasons |
|---|---|---|---|
| background | заднина | позадина | Two dictionaries and the Ministry of Culture's 2012 list for editors recommend „заднина“. Most people write „позадина“ |
| link | линк | врска | „Линк“ is much more common in everyday use, and „врска“ also means a network connection. The linguists we found recommend „врска“, which is also more common in older software |
| map | мапа | карта | Both words are correct. Google and OpenStreetMap use „карта“, but it is also a ticket and a bank card |
| passkey | криптографски клуч | клуч за пристап, пристапен клуч | Chrome and Android, both from Google, use „криптографски клуч“. „Клуч за пристап“ (Signal) and „пристапен клуч“ (Microsoft) are easier to understand, but we found them only in later translations |
| plugin | додаток | приклучок, плагин | WordPress uses „додаток“. KDE, GNOME and Chrome use „приклучок“, but in school books that is a connector on a computer |
| prefer | претпочита | преферира | Both words are in the digital dictionary [drmj]. Android, Chrome and Microsoft use „претпочита“; „преферира“ is mostly in GNOME |
| query (database) | прашалник | барање, упит, прашање | „Прашалник“ is in the school programme and in Microsoft Access. Outside databases it means a questionnaire, so it can confuse |
| slideshow | слајдшоу | приказ на слајдови | „Слајдшоу“ is shorter, which matters on a button, but it is not in the digital dictionary [drmj]. Microsoft and ChromeOS use „приказ на слајдови“ |
| tab | јазиче (in a browser); картичка (in a dialog) | таб, ливче | In a browser, Firefox and GNOME use „јазиче“ and Chrome „картичка“. In a dialog, Microsoft and school books use „картичка“. In speech „таб“ is the most common |
| trash | корпа | отпад, ѓубре, канта за отпадоци | „Корпа“ is short and Android uses it, but it is also a shopping basket. GNOME and Mozilla use „ѓубре“ |

## 8. Before you hand in the translation

1. **Find out where the string appears.** "Archive" can be a noun („Архива“) or a command („Архивирај“), and "Empty" can be a state („Празно“) or a command („Испразни“). If one English string is used in two places with different meanings, ask the developer to split it.
2. **For specialist terms, ask somebody from the field.** For example, „кадар“ is not a good translation of "video frame", because in film it is a whole uninterrupted shot. The glossary has „рамка“.
3. **Use the same word for the same thing in the whole app**, even if it is not the word recommended here.
4. **In texts for administrators, give the English term once:** „атрибут (claim)“. The documentation is mostly in English.
5. **The number of search results does not show how many people use a word.** Be careful with the Macedonian Wikipedia too: a bot has replaced words in thousands of its articles.

## Sources

The short names are keys in [`sources.yaml`](sources.yaml), with addresses and licences: `pravopis-2017` (the official orthography), `drmj` (digital dictionary), `friedman` (grammar), `cldr` (Unicode data for Macedonian), `microsoft-style-guide`, `foss-rules-2004` (rules of Free Software Macedonia), `makedonskijazik-mk` (school grammar).

The numbers in section 1 were counted on 29 December 2026. The search patterns are in `counts.tsv`, in the rows named `GUIDE`.

Licence: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
