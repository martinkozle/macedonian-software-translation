/** The picture on the first page: a photo app with the texts of the example, its mistakes marked. */

import { renderCorrection, renderWrongPiece } from "../src/correction.ts";
import { type Html, html, NOTHING } from "../src/html.ts";
import { icon } from "../src/icons.ts";
import { markMacedonian } from "../src/marks.ts";
import type { Finding, LocatedFinding } from "../src/review.ts";
import { messageDetail } from "../src/rule-groups.ts";
import { fill, formatNumber, inLanguage, type Language, TEXTS } from "../src/text.ts";
import { renderMessage, renderRuleName } from "../src/text-row.ts";
import type { Example } from "./example.ts";
import { renderPhoto, renderSceneDefinitions, type SceneName } from "./scenes.ts";

/**
 * The mistakes in the order in which the picture shows them: the message, the bar over the photos, the phone,
 * and the menu from the top to the bottom. A text can have two, so the word tells which.
 */
const STEPS = [
  { key: "download.running", fragment: "Превземањето" },
  { key: "download.running", fragment: "сеуште" },
  { key: "photos.selected", fragment: "one" },
  { key: "files.delete", fragment: "" },
  { key: "auth.pin", fragment: "PIN кодот" },
  { key: "nav.albums", fragment: "Aлбуми" }, // the first letter is Latin
  { key: "album.create", fragment: "Создади" },
  { key: "plugins.install", fragment: "плагин" },
  { key: "nav.settings", fragment: "Подесувања" },
] as const;

/** With 21 photos the mistake in the plural form shows, with 20 it does not. */
const COUNTS = [21, 20] as const;
type Count = (typeof COUNTS)[number];

/** Two photos in the picture are not selected; the last one is, if the count is 21. */
const PHOTOS: readonly { readonly scene: SceneName; readonly isSelected: boolean }[] = [
  { scene: "ohrid", isSelected: true },
  { scene: "kaneo", isSelected: true },
  { scene: "mountains", isSelected: true },
  { scene: "poppies", isSelected: false },
  { scene: "bridge", isSelected: true },
  { scene: "boat", isSelected: true },
  { scene: "peppers", isSelected: true },
  { scene: "night", isSelected: true },
  { scene: "kaneo", isSelected: false },
  { scene: "poppies", isSelected: true },
  { scene: "ohrid", isSelected: true },
  { scene: "boat", isSelected: true },
  { scene: "peppers", isSelected: true },
  { scene: "mountains", isSelected: true },
  { scene: "night", isSelected: true },
  { scene: "bridge", isSelected: true },
];
const PHOTO_OF_THE_COUNT = 5;

const ALBUMS: readonly { readonly name: string; readonly scene: SceneName }[] = [
  { name: "Одмор", scene: "boat" },
  { name: "Охрид", scene: "kaneo" },
  { name: "Крушево", scene: "poppies" },
];

export function renderPicture(language: Language, example: Example): Html {
  const text = TEXTS[language].example;
  return html`
    <section class="example" aria-labelledby="example-heading">
      <h2 id="example-heading">${text.heading}</h2>
      <div class="switch needs-script" role="group" aria-label="${text.view}">
        <button type="button" data-view="wrong" aria-pressed="true">${text.wrong}</button>
        <button type="button" data-view="corrected" aria-pressed="false">${text.corrected}</button>
      </div>
      <div class="picture-box">
      <div id="picture" class="picture" data-view="wrong" data-count="${COUNTS[0]}">
        ${renderSceneDefinitions()}
        ${renderWindow(language, example)}
        ${renderPhone(language, example)}
        ${renderControls(language)}
      </div>
      </div>
    </section>`;
}

// ---------------------------------------------------------------- the app

function renderWindow(language: Language, example: Example): Html {
  return html`
        <div id="window" class="window" lang="mk">
          <div class="title-bar">
            <div class="lights" aria-hidden="true"><i></i><i></i><i></i></div>
            <p lang="${language}">${TEXTS[language].example.window}</p>
          </div>
          <div class="toast">
            <i class="ring" aria-hidden="true"></i>
            <p>${renderText(example, "download.running")}</p>
          </div>
          <div class="toolbar">
            <p class="selected">${renderSelected(example)}</p>
            <p class="app-button">${renderDelete(example)}</p>
          </div>
          <div class="photos" aria-hidden="true">${PHOTOS.map(renderGridPhoto)}</div>
          <div class="sidebar">
            <p class="item current">${icon("album")}<span>${renderText(example, "nav.albums")}</span></p>
            ${ALBUMS.map(({ name, scene }) => html`<p class="album">${renderPhoto(scene, true)}${name}</p>`)}
            <p class="item app-button">${icon("plus")}<span>${renderText(example, "album.create")}</span></p>
            <p class="item">${icon("plug")}<span>${renderText(example, "plugins.install")}</span></p>
            <p class="item">${icon("gear")}<span>${renderText(example, "nav.settings")}</span></p>
          </div>
          ${renderCallout(language, example)}
        </div>`;
}

function renderGridPhoto(photo: (typeof PHOTOS)[number], index: number): Html {
  const selection = index === PHOTO_OF_THE_COUNT ? " if-21" : "";
  return html`<div class="tile">${renderPhoto(photo.scene, index >= PHOTOS.length / 2)}<i></i>${photo.isSelected ? html`<i class="tick${selection}"></i>` : NOTHING}</div>`;
}

function renderPhone(language: Language, example: Example): Html {
  const keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "", "0", ""];
  return html`
        <div id="phone" class="phone" lang="mk">
          <div class="cover" aria-hidden="true">${renderPhoto("shore")}</div>
          <p class="sample" lang="${language}">${TEXTS[language].example.phone}</p>
          <p class="question">${renderText(example, "auth.pin")}</p>
          <div class="pins" aria-hidden="true"><i class="full"></i><i class="full"></i><i></i><i></i></div>
          <div class="keys" aria-hidden="true">${keys.map((key) => (key ? html`<b>${key}</b>` : html`<span></span>`))}</div>
        </div>`;
}

// ---------------------------------------------------------------- its texts

/** The text twice, with marked mistakes and corrected; the style shows one of them. */
function renderText(example: Example, key: string): Html {
  const wrong = textOf(example.wrong, key);
  const findings = findingsOf(example, key);
  const pieces = markMacedonian({ key, english: "", macedonian: wrong }, findings);
  return html`<span class="wrong">${pieces.map((piece) =>
    piece.kind === "mark"
      ? renderSpot(
          findStep(key, piece.text),
          piece.level,
          renderWrongPiece(piece.text, piece.suggestion, piece.level),
        )
      : html`${piece.text}`,
  )}</span><span class="corrected">${renderChange(wrong, textOf(example.corrected, key))}</span>`;
}

/** The whole text is the mark, because the number is missing in it. */
function renderDelete(example: Example): Html {
  const key = "files.delete";
  const corrected = COUNTS.map(
    (count) =>
      html`<span class="if-${count}"><ins>${formatMessage(textOf(example.corrected, key), count)}</ins></span>`,
  );
  return html`<span class="wrong">${renderSpot(findStep(key, ""), "error", html`${textOf(example.wrong, key)}`)}</span><span class="corrected">${corrected}</span>`;
}

function renderSelected(example: Example): Html {
  const key = "photos.selected";
  const step = findStep(key, "one");
  const wrong = COUNTS.map((count) => {
    const isWrong = count === COUNTS[0];
    const [before = "", number = "", after = ""] = formatMessage(textOf(example.wrong, key), count).split(
      /(\d+)/,
    );
    const spot = renderSpot(step, isWrong ? "error" : "no-mistake", html`${number}`);
    return html`<span class="if-${count}">${before}${spot}${after}</span>`;
  });
  const corrected = COUNTS.map((count) => {
    const message = formatMessage(textOf(example.corrected, key), count);
    const before = formatMessage(textOf(example.wrong, key), count);
    return html`<span class="if-${count}">${renderChange(before, message)}</span>`;
  });
  return html`<span class="wrong">${wrong}</span><span class="corrected">${corrected}</span>`;
}

function renderSpot(step: number, kind: string, content: Html): Html {
  return html`<button type="button" class="spot ${kind}" data-step="${step}" aria-pressed="${step === 0 ? "true" : "false"}">${content}</button>`;
}

/** The words that differ from the wrong text are marked as corrected. */
function renderChange(wrong: string, corrected: string): Html {
  const [before, after] = [wrong.split(" "), corrected.split(" ")];
  const shorter = Math.min(before.length, after.length);
  let start = 0;
  while (start < shorter && before[start] === after[start]) start += 1;
  let end = 0;
  while (end < shorter - start && before.at(-1 - end) === after.at(-1 - end)) end += 1;
  const changed = after.slice(start, after.length - end).join(" ");
  if (!changed) return html`${corrected}`;
  const head = after.slice(0, start).map((word) => `${word} `);
  const tail = after.slice(after.length - end).map((word) => ` ${word}`);
  return html`${head.join("")}<ins>${changed}</ins>${tail.join("")}`;
}

/** Chooses the form of an ICU plural message as an app does. Enough for the messages of the example. */
function formatMessage(message: string, count: Count): string {
  const form = new Intl.PluralRules("mk").select(count);
  const chosen = new RegExp(`${form} \\{([^}]*)\\}`).exec(message)?.[1];
  if (!chosen) throw new Error(`no form „${form}“ in: ${message}`);
  return chosen.replace("#", String(count));
}

function textOf(texts: Example["wrong"], key: string): string {
  const text = texts[key];
  if (!text) throw new Error(`the example has no text ${key}`);
  return text;
}

// ---------------------------------------------------------------- the message at a mistake

function renderCallout(language: Language, example: Example): Html {
  return html`
        <div id="callout" class="callout error" lang="${language}" aria-live="polite">
          ${STEPS.map(({ key, fragment }, step) => {
            const finding = findingAt(example, key, fragment);
            return html`<div class="note" data-note="${step}"${step > 0 ? html` inert` : NOTHING}>${renderNote(language, key, finding)}</div>`;
          })}
          <p class="big corrected">${TEXTS[language].example.correctedMeaning}</p>
        </div>`;
}

function renderNote(language: Language, key: string, finding: Finding): Html {
  const rule = html`<p>${renderRuleName(language, finding.rule)}</p>`;
  const code = html`<code>${key}</code>`;
  if (key === "photos.selected") return html`${renderPluralNote(language, finding)}${code}`;
  if (!finding.suggestion) {
    return html`<p class="big">${renderMessage(language, inLanguage(language, finding.message))}</p>${code}`;
  }
  const correction = renderCorrection(finding.fragment, finding.suggestion, finding.level);
  // The title of a glossary rule is the same pair again.
  const reason =
    finding.level === "term"
      ? html`<p>${renderMessage(language, inLanguage(language, finding.message))}</p>`
      : rule;
  return html`<p class="big">${correction}</p>${reason}${code}`;
}

function renderPluralNote(language: Language, finding: Finding): Html {
  const text = TEXTS[language].example;
  const detail = messageDetail(finding, language === "mk" ? "macedonian" : "english");
  return html`<div class="if-21"><p class="big">${renderRuleName(language, finding.rule)}</p><p>${renderMessage(language, detail)}</p></div>
            <div class="if-20"><p class="big">${text.hiddenMistake}</p></div>
            <div class="switch needs-script" role="group" aria-label="${text.counts}">${COUNTS.toReversed().map(
              (count) =>
                html`<button type="button" data-count="${count}" aria-pressed="${count === COUNTS[0] ? "true" : "false"}">${count}</button>`,
            )}</div>`;
}

function renderControls(language: Language): Html {
  const text = TEXTS[language].example;
  const position = fill(text.position, {
    number: "1",
    total: formatNumber(language, STEPS.length),
  });
  return html`
        <div class="controls needs-script">
          <div class="turn wrong">
            <button type="button" data-move="-1" aria-label="${text.previous}">${icon("left")}</button>
            <button type="button" data-move="1" aria-label="${text.next}">${icon("right")}</button>
          </div>
          <span id="position" class="wrong">${position}</span>
          <p class="corrected">${text.correctedMeaning}</p>
          <a class="outline" href="#example">${text.open}</a>
        </div>`;
}

// ---------------------------------------------------------------- findings

function findStep(key: string, fragment: string): number {
  const step = STEPS.findIndex((candidate) => candidate.key === key && candidate.fragment === fragment);
  if (step < 0) throw new Error(`the picture has no step for „${fragment}“ in ${key}`);
  return step;
}

function findingsOf(example: Example, key: string): Finding[] {
  return example.review.findings
    .filter((located: LocatedFinding) => located.key === key)
    .map(({ finding }) => finding);
}

function findingAt(example: Example, key: string, fragment: string): Finding {
  const finding = findingsOf(example, key).find((candidate) => candidate.fragment === fragment);
  if (!finding) throw new Error(`the checker does not find „${fragment}“ in ${key}`);
  return finding;
}
