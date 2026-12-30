/** Connects the page with the checker: the choice of files, the state line and the result. */

import { Checker } from "./checker.ts";
import { enableCopyButton } from "./copy.ts";
import { getElement } from "./elements.ts";
import { type Selection, type SourceFile, selectFiles } from "./files.ts";
import { INSTALL_CLAUDE, INSTALL_OTHERS, SKILL_PROMPT } from "./prompts.ts";
import { ResultView } from "./result-view.ts";
import { parseReview } from "./review.ts";
import { fill, inLanguage, type Language, TEXTS } from "./text.ts";

const language: Language = document.documentElement.lang === "en" ? "en" : "mk";
const text = TEXTS[language];

const state = getElement("state", HTMLParagraphElement);
const problem = getElement("problem", HTMLParagraphElement);
const input = getElement("files", HTMLInputElement);
const dropArea = getElement("drop-area", HTMLDivElement);
const resultView = new ResultView(language);

/** Created after the page is shown, because Python is large. */
let checker: Checker | null = null;
let isLoaded = false;
let hasLoadFailed = false;
/** One file of two, while the page waits for the other language. */
let waitingFile: SourceFile | null = null;
/** Counts the selections, so that the answer to an earlier one is not shown. */
let latestSelection = 0;

function setState(message: string, detail = ""): void {
  state.textContent = message;
  problem.textContent = detail;
  problem.hidden = detail === "";
  // On a phone the line can be below the window.
  if (latestSelection > 0) (detail ? problem : state).scrollIntoView({ block: "nearest" });
}

/** Shows why there is no result. An earlier result would look like the answer, so it goes. */
function refuse(message: string, detail = ""): void {
  setState(message, detail);
  state.classList.add("refused");
  resultView.hideEarlierResult();
}

// ---------------------------------------------------------------- the checker

function startChecker(): Checker {
  const started = new Checker();
  started.ready.then(
    () => {
      isLoaded = true;
      if (latestSelection === 0) setState(text.state.ready);
    },
    (error: unknown) => {
      console.error(error);
      hasLoadFailed = true;
      refuse(text.state.loadFailed);
    },
  );
  return started;
}

async function check(files: readonly SourceFile[]): Promise<void> {
  const selection = latestSelection;
  const names = [...new Set(files.map((file) => file.name))].join(", "); // two files strings.xml: once
  if (hasLoadFailed) return refuse(text.state.loadFailed);
  checker ??= startChecker();
  if (!isLoaded) {
    setState(fill(text.state.waiting, { files: names }));
    await checker.ready;
    if (selection !== latestSelection) return;
  }
  setState(fill(text.state.checking, { files: names }));
  const review = await checker.check(files);
  if (selection !== latestSelection) return;
  if ("problem" in review) {
    refuse(fill(text.state.unreadable, { file: names }), inLanguage(language, review.problem));
  } else {
    setState(fill(text.state.done, { files: names }));
    resultView.show(names, review);
  }
}

// ---------------------------------------------------------------- the choice of files

async function choose(files: readonly File[]): Promise<void> {
  if (files.length === 0) return;
  latestSelection += 1;
  const selection = latestSelection;
  state.classList.remove("refused");
  try {
    const chosen = await Promise.all(files.map(readFile));
    if (selection === latestSelection) await handle(selectFiles(chosen, waitingFile));
  } catch (error) {
    if (hasLoadFailed || selection !== latestSelection) return;
    console.error(error);
    refuse(text.state.crashed);
  }
}

async function readFile(file: File): Promise<SourceFile> {
  return { name: file.name, bytes: new Uint8Array(await file.arrayBuffer()) };
}

async function handle(selection: Selection): Promise<void> {
  waitingFile = null;
  switch (selection.kind) {
    case "complete":
      return check(selection.files);
    case "needs-other": {
      waitingFile = selection.file;
      const message = selection.isMacedonian ? text.state.needsEnglish : text.state.needsMacedonian;
      return setState(fill(message, { file: selection.file.name }));
    }
    case "unknown-type":
      return refuse(fill(text.state.unknownType, { file: selection.file.name }));
    case "too-many":
      return refuse(text.state.tooMany);
    case "no-macedonian":
      return refuse(text.state.noMacedonian);
  }
}

input.addEventListener("change", async () => {
  await choose([...(input.files ?? [])]);
  input.value = ""; // so that the same file can be chosen again after a correction
});

// A file can be dropped anywhere: outside the area the browser would open it and leave the page.
document.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropArea.classList.add("dragging");
});
document.addEventListener("dragleave", (event) => {
  if (event.relatedTarget === null) dropArea.classList.remove("dragging");
});
document.addEventListener("drop", (event) => {
  event.preventDefault();
  dropArea.classList.remove("dragging");
  void choose([...(event.dataTransfer?.files ?? [])]);
});

// ---------------------------------------------------------------- start

const copied = { "copy-prompt": SKILL_PROMPT, "copy-claude": INSTALL_CLAUDE, "copy-others": INSTALL_OTHERS };
for (const [id, content] of Object.entries(copied)) {
  enableCopyButton(getElement(id, HTMLButtonElement), () => content, text.copy);
}

async function adoptExample(): Promise<void> {
  const response = await fetch(new URL("example.json", import.meta.url));
  const review = parseReview(await response.text());
  if (latestSelection === 0 && !("problem" in review)) resultView.adoptExample("en.json, mk.json", review);
}

setState(text.state.loading);
void adoptExample();
requestAnimationFrame(() =>
  setTimeout(() => {
    checker ??= startChecker();
  }),
);
