/** The panel that takes the files, in each of its states. The build puts the first state in the page. */

import { type Choice, describeChoice } from "./choice.ts";
import { previewFile } from "./file-preview.ts";
import { ACCEPTED_FORMATS, isKnownType, type SourceFile, splitName } from "./files.ts";
import { type Html, html, NOTHING } from "./html.ts";
import { type Language, TEXTS } from "./text.ts";

/** What the drawn files have in them, as a file of each kind has it. */
const SAMPLES = [
  { key: "open", english: "Open", macedonian: "Отвори" },
  { key: "save", english: "Save", macedonian: "Зачувај" },
  { key: "folder", english: "Folder", macedonian: "Папка" },
  { key: "trash", english: "Trash", macedonian: "Корпа" },
  { key: "search", english: "Search", macedonian: "Пребарај" },
  { key: "settings", english: "Settings", macedonian: "Поставки" },
] as const;

/** More files than this do not fit as drawings; then only their names are listed. */
const DRAWINGS = 2;

export function renderPanel(language: Language, choice: Choice): Html {
  const { panel } = TEXTS[language];
  if (choice.kind === "empty") return renderEmpty(language, choice.isLoaded);
  const { heading, detail } = describeChoice(language, choice);
  return html`
    <h2 id="panel-heading">${heading}</h2>
    ${detail ? html`<p class="detail">${detail}</p>` : NOTHING}
    ${renderChosen(choice)}
    ${choice.kind === "waiting" || choice.kind === "checking" ? renderProgress(heading) : renderRemedy(language, choice)}
    ${choice.kind === "needs-other" ? html`<p class="panel-note"><button type="button" class="text-button" data-action="start-over">${panel.startOver}</button></p>` : NOTHING}`;
}

function renderEmpty(language: Language, isLoaded: boolean): Html {
  const { panel } = TEXTS[language];
  const [single, paired] = ACCEPTED_FORMATS;
  return html`
    <h2 id="panel-heading"><span class="for-mouse">${panel.drop}</span><span class="for-touch">${panel.choose}</span></h2>
    <div class="kinds">
      ${renderKind([renderPo()], panel.oneFile, single)}
      ${renderKind([renderJson("en.json", "english"), renderJson("mk.json", "macedonian")], panel.twoFiles, paired)}
    </div>
    ${renderButton(panel.button, "choose-file")}
    <p class="panel-note needs-script">${panel.privacy}</p>
    ${renderProgress(panel.loading, isLoaded)}`;
}

function renderRemedy(language: Language, choice: Choice): Html {
  const { panel } = TEXTS[language];
  if (choice.kind !== "refused") return renderButton(panel.button, "choose-file");
  const { remedy } = choice.refusal;
  return renderButton(remedy === "reload" ? panel.reload : panel.another, remedy);
}

function renderButton(label: string, action: "choose-file" | "reload"): Html {
  return html`<button type="button" class="solid pick needs-script" data-action="${action}">${label}</button>`;
}

/** It keeps its place when it is done, so that nothing moves under the mouse. */
function renderProgress(label: string, isDone = false): Html {
  return html`<div class="progress needs-script${isDone ? " done" : ""}" role="progressbar" aria-label="${label}"></div>`;
}

// ---------------------------------------------------------------- the two kinds of translations

function renderKind(pages: readonly Html[], name: string, formats: readonly string[]): Html {
  return html`
      <div class="kind">
        <div class="stack" aria-hidden="true">${pages}</div>
        <p><b>${name}</b> <span class="formats">${formats.map((format) => html`<span>${format}</span> `)}</span></p>
      </div>`;
}

function renderPo(): Html {
  const entries = SAMPLES.map(
    ({ english, macedonian }) => html`<span>msgid "${english}"
msgstr <b>"${macedonian}"</b></span>`,
  );
  return renderPage("mk.po", html`${entries}`, "macedonian");
}

function renderJson(name: string, language: "english" | "macedonian"): Html {
  const lines = SAMPLES.map(
    (sample) => html`  "${sample.key}": <b>"${sample[language]}"</b>,
`,
  );
  return renderPage(
    name,
    html`{
${lines}`,
    language,
  );
}

// ---------------------------------------------------------------- the chosen files

function renderChosen(choice: Exclude<Choice, { kind: "empty" }>): Html {
  if (choice.kind === "needs-other") {
    const file = renderFile(choice.file, null);
    const slot = html`<div class="slot" aria-hidden="true">${choice.isMacedonian ? "EN" : "MK"}</div>`;
    return html`<div class="files">${choice.isMacedonian ? [slot, file] : [file, slot]}</div>`;
  }
  const { files, kind } = choice;
  const brokenLine = kind === "refused" ? choice.refusal.brokenLine : null;
  const content =
    files.length > DRAWINGS
      ? html`<ul>${files.map(({ name }) => html`<li>${renderName(name)}</li>`)}</ul>`
      : html`${files.map((file) => renderFile(file, brokenLine))}`;
  return html`<div class="files ${kind}">${content}</div>`;
}

/** The start of the file, or the place of the broken line. A file of an unknown type can be anything. */
function renderFile(file: SourceFile, brokenLine: number | null): Html {
  if (!isKnownType(file)) {
    const { extension } = splitName(file.name);
    return renderPage(file.name, html`<strong>${extension.length > 1 ? extension : "?"}</strong>`, "unknown");
  }
  const { lines, brokenIndex } = previewFile(file, brokenLine);
  const content = lines.map((line, index) =>
    index === brokenIndex ? html`<mark class="error">${line || " "}</mark>` : html`${`${line}\n`}`,
  );
  return renderPage(file.name, html`${content}`, "chosen");
}

/** A drawn file: a sheet with a cut corner, its name and the start of its text. */
function renderPage(name: string, content: Html, kind: string): Html {
  return html`<div class="page ${kind}">${renderName(name)}<pre aria-hidden="true">${content}</pre></div>`;
}

/** If there is no room, the end of the stem is cut and never the extension. */
export function renderName(name: string): Html {
  const { stem, extension } = splitName(name);
  return html`<span class="file-name" title="${name}"><span>${stem}</span>${extension}</span>`;
}
