# The Macedonian translation of Immich

[Immich](https://immich.app) is an app for backing up and viewing photos on your own server. Volunteers translate it on [Weblate](https://hosted.weblate.org/projects/immich). This page explains how most of the Macedonian text was made and how you can report a word you find wrong. AI agents drafted it for Martin, who submitted the translation. It is not an official Immich page.

[На македонски](#на-македонски)

## How it was made

- **Older texts by volunteers were there first.** They were kept unless they had a mistake, were out of date, or used another word for the same thing.
- **AI models wrote the new texts.** Models of two companies (Claude from Anthropic and GPT from OpenAI) made separate drafts without seeing each other. For each text they had the English, the place in the app, the agreed terms, and examples from older translations of other programs.
- **Another agent chose between the drafts** without knowing which model wrote which. A further one looked for mistakes in the result.
- **Scripts checked** the placeholders, tags, plural forms, letters and agreed terms.
- **Martin, a native speaker, read only a part.** He decided some of the contested words and read a small part of the texts. He accepted the rest as a whole and did not read them one by one. After that, agents went over all texts once more.
- Texts for which no use was found in the code of Immich are translated too, but nobody could check where they appear.

Most of the text has not been read by a person. Mistakes are likely in places where the English is short and the screen decides the meaning.

## Disputed words

The words come from the [glossary](README.md). For these, the sources disagree:

| English | In Immich | Also used |
|---|---|---|
| asset (a photo or video) | ставка | средство, ресурс |
| background | заднина | позадина |
| link | линк | врска |
| map | мапа | карта |
| passkey | криптографски клуч | клуч за пристап |
| slideshow | слајдшоу | приказ на слајдови |
| trash | корпа | ѓубре, отпад |

The reasons and the arguments against each choice are in [dist/GLOSSARY.md](dist/GLOSSARY.md).

## How to report a word

- **One text in Immich is wrong, unclear or cut off:** find it on [Weblate](https://hosted.weblate.org/projects/immich) and write a comment there. Say on which screen you saw it. If you do not use Weblate, open an issue in this repository.
- **A word is wrong everywhere:** open an issue in this repository and name the glossary entry. If it changes, it has to change in all texts, so please do not change it in one place only.
- Please do not report wording to the developers of Immich. They do not write the Macedonian text.

Write in Macedonian or English. "This sounds strange to me" is a useful report too, if you say what you would write.

## Licence

The translated texts are part of Immich and follow its licence. The CC0 licence of the glossary does not apply to them.

---

## На македонски

[Immich](https://immich.app) е апликација за чување и прегледување фотографии на сопствен сервер. Ја преведуваат волонтери на [Weblate](https://hosted.weblate.org/projects/immich). Тука е објаснето како е направен најголемиот дел од македонскиот текст и како да пријавите збор што ви се чини погрешен. Страницата ја напишаа AI-агенти за Мартин, кој го испрати преводот. Ова не е официјална страница на Immich.

**Како е направен преводот**

- **Веќе имаше текстови од волонтери.** Тие се задржани, освен ако имале грешка, биле застарени или за ист поим користеле друг збор.
- **Новите текстови ги напишаа AI-модели.** Модели од две компании (Claude од Anthropic и GPT од OpenAI) направија одделни нацрти без да ги видат нацртите на другите. За секој текст ги имаа англискиот текст, местото во апликацијата, договорените термини и примери од постари преводи на други програми.
- **Друг агент избираше меѓу нацртите** без да знае кој модел што напишал. Потоа уште еден бараше грешки во резултатот.
- **Скрипти ги проверија** променливите, ознаките, формите за множина, буквите и договорените термини.
- **Мартин, чиј мајчин јазик е македонскиот, прочита мал дел од текстовите** и одлучи за дел од спорните зборови. Останатите текстови ги прифати без да ги чита еден по еден. Потоа агентите уште еднаш ги прегледаа сите.
- Преведени се и текстовите за кои не најдовме употреба во кодот на Immich, но за нив не можевме да провериме каде се појавуваат.

Повеќето текстови ги провериле само агенти и скрипти. Грешки се најверојатни таму каде што англискиот текст е краток, а значењето зависи од тоа на кој екран стои.

**Спорни зборови**

Зборовите се од [поимникот](README.mk.md). За овие изворите не се согласуваат:

| Англиски | Во Immich | Се користи и |
|---|---|---|
| asset (фотографија или видео) | ставка | средство, ресурс |
| background | заднина | позадина |
| link | линк | врска |
| map | мапа | карта |
| passkey | криптографски клуч | клуч за пристап |
| slideshow | слајдшоу | приказ на слајдови |
| trash | корпа | ѓубре, отпад |

Причините и аргументите против секој избор се во [dist/GLOSSARY.md](dist/GLOSSARY.md) (на англиски).

**Како да пријавите збор**

- **Некој текст во Immich е погрешен, нејасен или не се гледа цел:** најдете го на [Weblate](https://hosted.weblate.org/projects/immich) и напишете коментар. Наведете на кој екран сте го виделе. Ако не користите Weblate, отворете пријава (issue) во овој репозиториум.
- **Зборот е погрешен насекаде:** отворете пријава во овој репозиториум и наведете го записот од поимникот. Ако се смени, треба да се смени во сите текстови, па не менувајте го само на едно место.
- Не пријавувајте зборови кај програмерите на Immich. Тие не го пишуваат македонскиот текст.

Пишувајте на македонски или на англиски. И „ова ми звучи чудно“ е корисна пријава, ако напишете како вие би го кажале.

**Лиценца**

Преведените текстови се дел од Immich и за нив важи неговата лиценца. Лиценцата CC0 на поимникот не важи за нив.
