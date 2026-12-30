/** The part of the page with the result: the counts, the choices and the texts with their notes. */

import { enableCopyButton } from "./copy.ts";
import { getElement } from "./elements.ts";
import { applyFilter, type Filter, groupByText, NO_FILTER, type NotedText } from "./noted-texts.ts";
import { findingsPrompt } from "./prompts.ts";
import {
  moreLabel,
  renderLevelChoice,
  renderMessageOptions,
  renderNothingFound,
  renderSummary,
  renderTexts,
  resultHeading,
} from "./report.ts";
import { LEVELS, type Review } from "./review.ts";
import { type Language, TEXTS } from "./text.ts";

/** A browser shows this many at once; more would make a long result slow. */
const TEXTS_AT_ONCE = 100;

export class ResultView {
  readonly #language: Language;
  readonly #section = getElement("result", HTMLElement);
  readonly #heading = getElement("result-heading", HTMLHeadingElement);
  readonly #exampleFiles = getElement("example-files", HTMLParagraphElement);
  readonly #summary = getElement("summary", HTMLParagraphElement);
  readonly #tools = getElement("result-tools", HTMLDivElement);
  readonly #levels = getElement("levels", HTMLFieldSetElement);
  readonly #messageChoice = getElement("message-choice", HTMLLabelElement);
  readonly #messages = getElement("messages", HTMLSelectElement);
  readonly #nothing = getElement("nothing", HTMLDivElement);
  readonly #list = getElement("texts", HTMLOListElement);
  readonly #more = getElement("more", HTMLButtonElement);

  #isExample = true;
  #files = "";
  #texts: readonly NotedText[] = [];
  #filter: Filter = NO_FILTER;

  constructor(language: Language) {
    this.#language = language;
    this.#levels.addEventListener("change", () => this.#chooseLevel());
    this.#messages.addEventListener("change", () => this.#chooseMessage());
    this.#more.addEventListener("click", () => this.#showMore());
    const button = getElement("copy-findings", HTMLButtonElement);
    enableCopyButton(
      button,
      () => findingsPrompt(this.#files, applyFilter(this.#texts, this.#filter)),
      TEXTS[language].copy,
    );
  }

  /** The example is in the page already; this makes its choices work. */
  adoptExample(files: string, review: Review): void {
    this.#files = files;
    this.#texts = groupByText(review.findings);
  }

  show(files: string, review: Review): void {
    this.#isExample = false;
    this.#files = files;
    this.#texts = groupByText(review.findings);
    this.#filter = NO_FILTER;
    const isClean = this.#texts.length === 0;
    this.#heading.textContent = resultHeading(this.#language, files);
    this.#exampleFiles.hidden = true;
    this.#summary.innerHTML = renderSummary(this.#language, review).source;
    this.#tools.hidden = isClean;
    this.#nothing.hidden = !isClean;
    this.#nothing.innerHTML = isClean ? renderNothingFound(this.#language, review).source : "";
    this.#levels.innerHTML = renderLevelChoice(this.#language, this.#texts, this.#filter).source;
    this.#update();
    this.#section.hidden = false;
    this.#heading.focus();
  }

  /** The example stays: its heading says what it is. */
  hideEarlierResult(): void {
    this.#section.hidden = !this.#isExample;
  }

  #chooseLevel(): void {
    const chosen = this.#levels.querySelector<HTMLInputElement>("input:checked")?.value;
    this.#filter = { level: LEVELS.find((level) => level === chosen) ?? null, message: null };
    this.#update();
  }

  #chooseMessage(): void {
    this.#filter = { ...this.#filter, message: this.#messages.value || null };
    this.#update();
  }

  #update(): void {
    const ofLevel = applyFilter(this.#texts, { ...this.#filter, message: null });
    const options = renderMessageOptions(this.#language, ofLevel, this.#filter);
    this.#messages.innerHTML = options.source;
    this.#messageChoice.hidden = options.source === "";
    this.#list.replaceChildren();
    this.#append(applyFilter(this.#texts, this.#filter));
  }

  /** Shows more texts and moves the focus to the first new one, because the button can disappear. */
  #showMore(): void {
    const shown = this.#list.childElementCount;
    this.#append(applyFilter(this.#texts, this.#filter));
    const firstNew = this.#list.children.item(shown);
    if (firstNew instanceof HTMLElement) {
      firstNew.tabIndex = -1;
      firstNew.focus({ preventScroll: true });
    }
  }

  #append(texts: readonly NotedText[]): void {
    const shown = this.#list.childElementCount;
    const next = texts.slice(shown, shown + TEXTS_AT_ONCE);
    this.#list.insertAdjacentHTML("beforeend", renderTexts(this.#language, next).source);
    const left = texts.length - shown - next.length;
    this.#more.hidden = left === 0;
    this.#more.textContent = moreLabel(this.#language, left);
  }
}
