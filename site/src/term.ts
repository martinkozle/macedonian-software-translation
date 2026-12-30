/** A term of the glossary, as the first page shows it. */

import { type Html, html, NOTHING } from "./html.ts";
import { type Language, TEXTS } from "./text.ts";

export interface Term {
  readonly english: string;
  readonly macedonian: string;
  /** Words that are often used for it but not chosen. */
  readonly rejected: readonly string[];
  readonly partOfSpeech: keyof typeof TEXTS.en.glossary.partsOfSpeech;
  /** Which meaning of the English word; empty if there is only one. */
  readonly sense: string;
}

/** More rejected words than this say nothing new. */
const REJECTED_WORDS = 3;

export function renderTerm(language: Language, term: Term): Html {
  const { english, partOfSpeech, macedonian, rejected, sense } = term;
  const { not, partsOfSpeech } = TEXTS[language].glossary;
  const words = rejected.slice(0, REJECTED_WORDS);
  const rejectedWords = html`<p class="rejected">${not} ${words.map((word, index) => html`${index > 0 ? ", " : ""}<span lang="mk">${word}</span>`)}</p>`;
  return html`<li>
      <p lang="en">${english} <small lang="${language}">${partsOfSpeech[partOfSpeech]}</small></p>
      <p class="chosen" lang="mk">${macedonian}</p>
      ${words.length > 0 ? rejectedWords : NOTHING}
      ${sense ? html`<p class="sense" lang="en">${sense}</p>` : NOTHING}
    </li>`;
}
