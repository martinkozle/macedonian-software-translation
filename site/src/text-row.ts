/** The HTML of one text with its findings: English, Macedonian with the marks, and the messages. */

import { renderWrongPiece } from "./correction.ts";
import { type Html, html, NOTHING } from "./html.ts";
import { icon } from "./icons.ts";
import { markEnglish, markMacedonian, type Piece } from "./marks.ts";
import type { LocatedFinding, Message, TextPair } from "./review.ts";
import { fill, type Language, TEXTS } from "./text.ts";

/** One text of a result. */
interface TextRow {
  /** All about the same text. */
  readonly findings: readonly LocatedFinding[];
  /** The messages, under the text or beside it. */
  readonly notes: Html;
  /** False if the heading over the texts shows the correction already. */
  readonly hasCorrections: boolean;
}

/** A longer piece without a mark is folded, and only this many letters stay on the side of a mark. */
const FOLD_FROM = 260;
const LETTERS_BESIDE_FOLD = 120;

/** A marked or a correct word up to this length stays on one line, so that „PIN-код“ is not cut in two. */
const UNBROKEN_LETTERS = 20;

/** The key that the checker gives to a finding about the header of a .po file. */
const HEADER = "header";

/** The key of a paragraph in a Markdown or .txt file, which has no other name. */
const LINE = /^line (\d+)$/;

/** Cyrillic words, also several with spaces and commas between them. */
const CYRILLIC_WORDS = /[Ѐ-ӿ]+(?:[\s,-]+[Ѐ-ӿ]+)*/g;

export function renderTextRow(language: Language, row: TextRow): Html {
  const [first] = row.findings;
  if (!first) return NOTHING;
  return first.pair
    ? renderPairRow(language, row, first.key, first.pair)
    : renderFileRow(language, row, first.key);
}

/** A finding without a text: about a key or about the header. */
function renderFileRow(language: Language, { notes }: TextRow, key: string): Html {
  const { result } = TEXTS[language];
  const name = key === HEADER ? html`${result.header}` : html`${result.key} <code>${key}</code>`;
  return html`
      <li class="row">
        <div class="english">${name}</div>
        <div class="notes">${notes}</div>
      </li>`;
}

function renderPairRow(language: Language, row: TextRow, key: string, pair: TextPair): Html {
  const findings = row.findings.map(({ finding }) => finding);
  const english = fold(markEnglish(pair, findings));
  const macedonian = fold(markMacedonian(pair, findings));
  const isFolded = [...english, ...macedonian].some((part) => part.isHidden);
  // The key of a gettext message is its whole English text.
  const ownKey = key === pair.english ? NOTHING : renderKey(language, key);
  const unfold = html`<button type="button" class="text-button unfold" data-action="unfold" aria-expanded="false">${TEXTS[language].result.wholeText}</button>`;
  return html`
      <li class="row">
        <div class="english"><span lang="en">${english.map((part) => renderPart(part, row.hasCorrections))}</span>${ownKey}</div>
        <div class="macedonian"><span lang="mk">${macedonian.map((part) => renderPart(part, row.hasCorrections))}</span>${isFolded ? unfold : NOTHING}</div>
        <div class="notes">${row.notes}</div>
      </li>`;
}

function renderKey(language: Language, key: string): Html {
  const line = LINE.exec(key)?.[1];
  return line
    ? html`<span class="key">${fill(TEXTS[language].result.line, { number: line })}</span>`
    : html`<code class="key">${key}</code>`;
}

/** In an English message the Macedonian words get their language, for their letter forms and for speech. */
export function renderMessage(language: Language, text: string): Html {
  if (language === "mk") return html`${text}`;
  const parts: Html[] = [];
  let position = 0;
  for (const match of text.matchAll(CYRILLIC_WORDS)) {
    parts.push(html`${text.slice(position, match.index)}<span lang="mk">${match[0]}</span>`);
    position = match.index + match[0].length;
  }
  return html`${parts}${text.slice(position)}`;
}

export function renderRuleName(language: Language, title: Message): Html {
  return renderMessage(language, language === "mk" ? title.macedonian : title.english);
}

// ---------------------------------------------------------------- long texts

interface Part {
  readonly piece: Piece;
  readonly isHidden: boolean;
}

/** Hides the middle of long pieces without a mark, so that the marks of a long text are seen at once. */
function fold(pieces: readonly Piece[]): Part[] {
  const isAlone = !pieces.some((piece) => piece.kind !== "plain");
  return pieces.flatMap((piece, index): Part[] => {
    if (piece.kind !== "plain" || piece.text.length < FOLD_FROM) return [{ piece, isHidden: false }];
    const { text } = piece;
    const start = index === 0 && !isAlone ? 0 : text.lastIndexOf(" ", LETTERS_BESIDE_FOLD) + 1;
    const space = text.indexOf(" ", text.length - LETTERS_BESIDE_FOLD);
    const end = index === pieces.length - 1 || space < 0 ? text.length : space;
    return [
      { piece: { kind: "plain", text: text.slice(0, start) }, isHidden: false },
      { piece: { kind: "plain", text: text.slice(start, end) }, isHidden: true },
      { piece: { kind: "plain", text: text.slice(end) }, isHidden: false },
    ];
  });
}

function unbroken(word: string): string {
  return word.length <= UNBROKEN_LETTERS ? "unbroken" : "";
}

function renderPart({ piece, isHidden }: Part, hasCorrections: boolean): Html {
  if (isHidden) return html`<span class="fold"><span>${piece.text}</span></span>`;
  switch (piece.kind) {
    case "plain":
      return html`${piece.text}`;
    case "mark": {
      const wrong = html`<mark class="${piece.level} ${unbroken(piece.text)}">${renderWrongPiece(piece.text, piece.suggestion, piece.level)}</mark>`;
      if (!hasCorrections || !piece.suggestion) return wrong;
      return html`<span class="change">${wrong}${icon("arrow")}<ins class="${unbroken(piece.suggestion)}">${piece.suggestion}</ins></span>`;
    }
    case "space":
      return html`<mark class="${piece.level} space">${piece.text}</mark>`;
    case "gap":
      return html` <span class="gap ${piece.level}">${piece.text}</span>`;
  }
}
