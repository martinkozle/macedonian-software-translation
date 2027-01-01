/** Connects the parts of the page: the choice of files, the checker, the picture and the result. */

import { Checker } from "./checker.ts";
import { acceptedFormats, type Choice, describeChoice, type Refusal } from "./choice.ts";
import { enableCopyButton } from "./copy.ts";
import { enableDrop } from "./drop.ts";
import { getElement } from "./elements.ts";
import { findBrokenFile, findBrokenLine } from "./file-preview.ts";
import { type SourceFile, selectFiles } from "./files.ts";
import { enableGlossarySearch } from "./glossary-search.ts";
import { Navigation } from "./navigation.ts";
import { renderNotice } from "./notice.ts";
import { renderPanel } from "./panel.ts";
import { PictureView } from "./picture-view.ts";
import { type Result, summarize } from "./result-page.ts";
import { ResultView } from "./result-view.ts";
import { type Message, parseReview } from "./review.ts";
import { fill, formatNumber, inLanguage, type Language, sentenceCase, TEXTS } from "./text.ts";

const language: Language = document.documentElement.lang === "en" ? "en" : "mk";
const { refusal, copy } = TEXTS[language];

const panel = getElement("panel", HTMLElement);
const notice = getElement("notice", HTMLDivElement);
const status = getElement("status", HTMLParagraphElement);
const input = getElement("files", HTMLInputElement);
const resultView = new ResultView(language);
const navigation = new Navigation(fillPlace);

/** Created after the page is shown, because Python is large. */
let checker: Checker | null = null;
let isLoaded = false;
let hasLoadFailed = false;
let current: Choice = { kind: "empty", isLoaded };
/** Counts the choices of files, so that the answer to an earlier one is not shown. */
let latestChoice = 0;

/** The results behind the two addresses. */
const results: { example: Result | null; result: Result | null } = { example: null, result: null };

// ---------------------------------------------------------------- what is shown

/** The panel shows it on the first page and the notice over a result, which stays until there is a new one. */
function show(choice: Choice): void {
  const hadFocus = panel.contains(document.activeElement);
  current = choice;
  panel.dataset.state = choice.kind;
  panel.innerHTML = renderPanel(language, choice).source;
  notice.innerHTML = renderNotice(language, choice).source;
  const { heading, detail } = describeChoice(language, choice);
  status.textContent = `${heading} ${detail}`.trim();
  if (hadFocus) panel.querySelector("button")?.focus({ preventScroll: true });
  if (navigation.isHome && choice.kind !== "empty") panel.scrollIntoView({ block: "nearest" });
}

function refuse(files: readonly SourceFile[], title: string, detail: string): void {
  const reason: Refusal = { title, detail, brokenLine: null, remedy: "choose-file" };
  show({ kind: "refused", files, refusal: reason });
}

/** Of two files only the broken one is shown, if it is known which one that is. */
function refuseUnreadable(files: readonly SourceFile[], problem: Message): void {
  const broken = findBrokenFile(files);
  const reason: Refusal = {
    title: refusal.unreadable,
    detail: sentenceCase(inLanguage(language, problem)),
    brokenLine: broken && findBrokenLine(problem.english),
    remedy: "choose-file",
  };
  show({ kind: "refused", files: broken ? [broken] : files, refusal: reason });
}

function fillPlace(place: "example" | "result"): boolean {
  const result = results[place];
  if (!result) return false;
  resultView.show(result);
  status.textContent = summarize(language, result.review);
  return true;
}

// ---------------------------------------------------------------- the checker

function startChecker(): Checker {
  const started = new Checker();
  started.ready.then(
    () => {
      isLoaded = true;
      if (current.kind === "empty") show({ kind: "empty", isLoaded });
    },
    (error: unknown) => {
      console.error(error);
      hasLoadFailed = true;
      if (current.kind === "empty" || current.kind === "waiting") refuseLoading([]);
    },
  );
  return started;
}

function refuseLoading(files: readonly SourceFile[]): void {
  const { loadFailed: title, loadFailedMeaning: detail } = refusal;
  show({ kind: "refused", files, refusal: { title, detail, brokenLine: null, remedy: "reload" } });
}

async function check(files: readonly SourceFile[]): Promise<void> {
  const choice = latestChoice;
  if (hasLoadFailed) return refuseLoading(files);
  checker ??= startChecker();
  if (!isLoaded) {
    show({ kind: "waiting", files });
    await checker.ready;
    if (choice !== latestChoice) return;
  }
  show({ kind: "checking", files });
  const review = await checker.check(files);
  if (choice !== latestChoice) return;
  if ("problem" in review) return refuseUnreadable(files, review.problem);
  if (review.checked === 0 && review.findings.length === 0) {
    const count = formatNumber(language, review.untranslated);
    return refuse(files, refusal.untranslated, fill(refusal.untranslatedMeaning, { count }));
  }
  const name = [...new Set(files.map((file) => file.name))].join(", "); // two files strings.xml: once
  const isAgain = results.result?.name === name;
  results.result = { name, review, isExample: false };
  show({ kind: "empty", isLoaded });
  navigation.open("result", isAgain);
}

// ---------------------------------------------------------------- the choice of files

async function choose(files: readonly File[]): Promise<void> {
  if (files.length === 0) return;
  latestChoice += 1;
  const choice = latestChoice;
  const chosen = await readFiles(files);
  if (choice !== latestChoice) return;
  if (!chosen) return refuse([], refusal.unreadable, files.map((file) => file.name).join(", "));
  try {
    await handle(chosen);
  } catch (error) {
    if (hasLoadFailed || choice !== latestChoice) return;
    console.error(error);
    refuse(chosen, refusal.crashed, refusal.crashedMeaning);
  }
}

/** Null if one cannot be read, for example because it is a folder. */
async function readFiles(files: readonly File[]): Promise<SourceFile[] | null> {
  try {
    return await Promise.all(files.map(readFile));
  } catch {
    return null;
  }
}

async function readFile(file: File): Promise<SourceFile> {
  return { name: file.name, bytes: new Uint8Array(await file.arrayBuffer()) };
}

async function handle(chosen: readonly SourceFile[]): Promise<void> {
  const selection = selectFiles(chosen, current.kind === "needs-other" ? current.file : null);
  switch (selection.kind) {
    case "complete":
      return check(selection.files);
    case "needs-other":
      return show(selection);
    case "unknown-type":
      return refuse([selection.file], refusal.unknownType, acceptedFormats(language));
    case "too-many":
      return refuse(chosen, refusal.tooMany, fill(refusal.bothLanguages, { type: selection.type }));
    case "no-pair":
      return refuse(chosen, refusal.tooMany, refusal.noPair);
    case "no-macedonian":
      return refuse(chosen, refusal.noMacedonian, refusal.noMacedonianMeaning);
  }
}

input.addEventListener("change", async () => {
  await choose([...(input.files ?? [])]);
  input.value = ""; // so that the same file can be chosen again after a correction
});

document.addEventListener("click", (event) => {
  const target = event.target instanceof Element ? event.target : null;
  const action = target?.closest<HTMLElement>("[data-action]")?.dataset.action;
  if (action === "start-over") show({ kind: "empty", isLoaded });
  else if (action === "home") navigation.goHome();
  else if (action === "reload") location.reload();
  else if (action === "choose-file" || panel.contains(target)) input.click(); // the whole panel is a button
});

enableDrop((files) => void choose(files));

// ---------------------------------------------------------------- start

for (const button of document.querySelectorAll<HTMLButtonElement>("[data-copy]")) {
  const label = button.querySelector<HTMLElement>(".label") ?? button;
  const text = label.textContent;
  // The command of the button, or the text beside it.
  const getText = (): string =>
    button.dataset.copy || (button.parentElement?.querySelector("pre")?.textContent ?? "");
  enableCopyButton({ button, label, getText, getLabel: () => text }, copy);
}
new PictureView(language);
enableGlossarySearch(language);

async function loadExample(): Promise<void> {
  const response = await fetch(new URL("example.json", import.meta.url));
  const review = parseReview(await response.text());
  if ("problem" in review) return;
  results.example = { name: "en.json, mk.json", review, isExample: true };
}

void loadExample().then(() => navigation.showAddress());
requestAnimationFrame(() =>
  setTimeout(() => {
    checker ??= startChecker();
  }),
);
