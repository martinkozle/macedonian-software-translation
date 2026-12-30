/** The HTML of a result. The build uses it for the example, the browser for the files of the visitor. */

import { type Html, html, NOTHING } from "./html.ts";
import { markPieces, type Piece } from "./marks.ts";
import { countLevel, countMessages, type Filter, type NotedText } from "./noted-texts.ts";
import { type Finding, LEVELS, type Level, type Message, type Review } from "./review.ts";
import { fill, formatNumber, inLanguage, type Language, plural, TEXTS } from "./text.ts";

/** With fewer notes than this, a choice of messages is no help. */
const NOTES_FOR_MESSAGE_CHOICE = 30;

/** Cyrillic words, also several with spaces and commas between them. */
const CYRILLIC_WORDS = /[Ѐ-ӿ]+(?:[\s,-]+[Ѐ-ӿ]+)*/g;

// ---------------------------------------------------------------- summary and filter

export function renderSummary(language: Language, review: Review): Html {
  const { result } = TEXTS[language];
  const checked = plural(language, review.checked, { one: result.checked_one, other: result.checked_other });
  const untranslated = plural(language, review.untranslated, {
    one: result.untranslated_one,
    other: result.untranslated_other,
  });
  return html`${checked}${review.untranslated > 0 ? `, ${untranslated}` : ""}.`;
}

/** The counts, which are also the choice of what to show. */
export function renderLevelChoice(language: Language, texts: readonly NotedText[], filter: Filter): Html {
  const { result } = TEXTS[language];
  const everything: Choice = {
    value: "",
    count: texts.length,
    name: plural(language, texts.length, { one: result.texts_one, other: result.texts_other }),
    meaning: result.textsMeaning,
  };
  return html`
    <legend>${result.filter}</legend>
    ${renderChoice(language, everything, filter)}
    ${LEVELS.map((level) => renderChoice(language, describeLevel(language, level, texts), filter))}`;
}

interface Choice {
  readonly value: Level | "";
  readonly count: number;
  readonly name: string;
  readonly meaning: string;
}

function describeLevel(language: Language, level: Level, texts: readonly NotedText[]): Choice {
  const { result } = TEXTS[language];
  const count = countLevel(texts, level);
  const names = {
    error: { one: result.errors_one, other: result.errors_other },
    warning: { one: result.warnings_one, other: result.warnings_other },
    term: { one: result.terms_one, other: result.terms_other },
  };
  const meanings = {
    error: result.errorsMeaning,
    warning: result.warningsMeaning,
    term: result.termsMeaning,
  };
  return { value: level, count, name: plural(language, count, names[level]), meaning: meanings[level] };
}

function renderChoice(language: Language, choice: Choice, filter: Filter): Html {
  const isChosen = choice.value === (filter.level ?? "");
  return html`
    <label class="choice">
      <input type="radio" name="level" value="${choice.value}"${isChosen ? html` checked` : NOTHING}>
      <span class="choice-count">${formatNumber(language, choice.count)}</span>
      <span class="choice-name${choice.value ? ` mark-${choice.value}` : ""}">${choice.name}</span>
      <span class="choice-meaning">${choice.meaning}</span>
    </label>`;
}

/** The options of the choice of messages; empty for a short result. */
export function renderMessageOptions(language: Language, texts: readonly NotedText[], filter: Filter): Html {
  const messages = countMessages(texts);
  const notes = messages.reduce((sum, message) => sum + message.count, 0);
  if (notes < NOTES_FOR_MESSAGE_CHOICE) return NOTHING;
  return html`
    <option value="">${TEXTS[language].result.allMessages}</option>
    ${messages.map(({ finding, count }) => {
      const { english } = finding.message;
      const label = `${formatNumber(language, count)} × ${inLanguage(language, finding.message)}`;
      return html`<option value="${english}"${filter.message === english ? html` selected` : NOTHING}>${label}</option>`;
    })}`;
}

// ---------------------------------------------------------------- texts with notes

export function renderTexts(language: Language, texts: readonly NotedText[]): Html {
  return html`${texts.map((text) => renderText(language, text))}`;
}

function renderText(language: Language, text: NotedText): Html {
  const pieces = text.pair ? markPieces(text.pair.macedonian, text.findings) : [];
  const marked = new Set(pieces.flatMap((piece) => piece.notes));
  const isNumbered = marked.size > 1;
  return html`
    <li class="text">
      ${renderKey(language, text)}
      ${text.pair ? html`<p class="english" lang="en">${text.pair.english}</p>` : NOTHING}
      ${text.pair ? html`<p class="macedonian" lang="mk">${pieces.map((piece) => renderPiece(piece, isNumbered))}</p>` : NOTHING}
      <ul class="notes">
        ${text.findings.map((finding, index) => renderNote(language, finding, isNumbered && marked.has(index + 1) ? index + 1 : null))}
      </ul>
    </li>`;
}

/** The key, unless it only repeats the English text, as in gettext files. */
function renderKey(language: Language, text: NotedText): Html {
  if (!text.pair) {
    return html`<p class="key">${TEXTS[language].result.wholeFile}: <span lang="en">${text.key}</span></p>`;
  }
  return text.key === text.pair.english ? NOTHING : html`<p class="key" lang="en">${text.key}</p>`;
}

function renderPiece(piece: Piece, isNumbered: boolean): Html {
  if (!piece.level) return html`${piece.text}`;
  const numbers = isNumbered ? html`<sup>${piece.notes.join(", ")}</sup>` : NOTHING;
  return html`<mark class="mark-${piece.level}">${piece.text}</mark>${numbers}`;
}

/** The number is the one beside the mark in the text; null if there is no need for one. */
function renderNote(language: Language, finding: Finding, number: number | null): Html {
  return html`
    <li>
      <span class="message">${number === null ? NOTHING : html`<sup>${number}</sup> `}${renderMessage(language, finding.message)}</span>
      <span class="level">${TEXTS[language].level[finding.level]}</span>
    </li>`;
}

/** In an English message the Macedonian words get their language, for their letter forms and for speech. */
function renderMessage(language: Language, message: Message): Html {
  if (language === "mk") return html`${message.macedonian}`;
  const text = message.english;
  const parts: Html[] = [];
  let position = 0;
  for (const match of text.matchAll(CYRILLIC_WORDS)) {
    parts.push(html`${text.slice(position, match.index)}<span lang="mk">${match[0]}</span>`);
    position = match.index + match[0].length;
  }
  return html`${parts}${text.slice(position)}`;
}

// ---------------------------------------------------------------- no texts to show

export function renderNothingFound(language: Language, review: Review): Html {
  const { result } = TEXTS[language];
  if (review.checked === 0) return html`<p class="nothing">${result.nothingChecked}</p>`;
  return html`<p class="nothing">${result.nothing}</p><p>${result.nothingMeaning}</p>`;
}

export function moreLabel(language: Language, count: number): string {
  const { result } = TEXTS[language];
  return plural(language, count, { one: result.moreTexts_one, other: result.moreTexts_other });
}

export function resultHeading(language: Language, files: string): string {
  return fill(TEXTS[language].result.heading, { files });
}
