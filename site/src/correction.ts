/** The HTML of "wrong → right", the form in which the whole page shows a mistake. */

import { type Difference, findDifference } from "./difference.ts";
import { type Html, html, NOTHING } from "./html.ts";
import { icon } from "./icons.ts";
import type { Level } from "./review.ts";

/** Stands between the two words in the titles of glossary rules. */
const ARROW = " → ";

export function renderCorrection(wrong: string, right: string, level: Level): Html {
  const difference = findLetters(wrong, right, level);
  const wrongWord = difference
    ? html`${difference.start}${renderLetters(difference.wrong)}${difference.end}`
    : html`${wrong}`;
  const rightWord = difference
    ? html`${difference.start}${renderLetters(difference.right)}${difference.end}`
    : html`${right}`;
  return html`<span class="correction" lang="mk"><del class="${level}${difference ? "" : " whole"}">${wrongWord}</del> ${icon("arrow")} <ins>${rightWord}</ins></span>`;
}

/** The title of a rule. That of a glossary word is a correction itself. */
export function renderRuleTitle(title: string, level: Level): Html {
  const [wrong = "", right] = title.split(ARROW);
  return level === "term" && right ? renderCorrection(wrong, right, level) : html`${title}`;
}

/** The wrong piece in its text, with the wrong letters stronger than the rest. */
export function renderWrongPiece(text: string, suggestion: string, level: Level): Html {
  const difference = suggestion ? findLetters(text, suggestion, level) : null;
  return difference
    ? html`${difference.start}${renderLetters(difference.wrong)}${difference.end}`
    : html`${text}`;
}

/** Only for spelling: the glossary has another word, and letters that the two share say nothing. */
function findLetters(wrong: string, right: string, level: Level): Difference | null {
  return level === "term" ? null : findDifference(wrong, right);
}

function renderLetters(letters: string): Html {
  return letters ? html`<b>${letters}</b>` : NOTHING;
}
