/** The page with a result: the filter, the search and the choice of a rule. */

import { enableCopyButton } from "./copy.ts";
import { getElement } from "./elements.ts";
import { downloadFindings } from "./findings-table.ts";
import { findingsPrompt, reviewPrompt } from "./prompts.ts";
import {
  isShort,
  type Result,
  renderByText,
  renderChange,
  renderCount,
  renderDock,
  renderGroup,
  renderNoMatch,
  renderResult,
  renderRules,
} from "./result-page.ts";
import { LEVELS, type Level, type LocatedFinding } from "./review.ts";
import { groupByRule, type RuleGroup } from "./rule-groups.ts";
import { highlight } from "./search-highlight.ts";
import { fill, formatNumber, type Language, TEXTS } from "./text.ts";

/** The group of all texts that a search found. */
const FOUND = "found";

/** What the visitor chose in a result. It is kept for the way back to it. */
interface Selection {
  level: Level | null;
  query: string;
  groupId: string;
  /** If the rule is gone after a correction, the next one has its place in the list. */
  groupIndex: number;
  /** The number of findings in the same file before the last correction. */
  readonly countBefore: number | null;
}

export class ResultView {
  readonly #language: Language;
  readonly #page = getElement("findings", HTMLDivElement);
  readonly #selections = new WeakMap<Result, Selection>();
  #result: Result | null = null;
  #selection: Selection = startSelection();
  #groups: readonly RuleGroup[] = [];

  constructor(language: Language) {
    this.#language = language;
    this.#page.addEventListener("click", (event) => {
      if (event.target instanceof Element) this.#handleClick(event.target);
    });
    this.#page.addEventListener("input", (event) => {
      if (event.target instanceof HTMLInputElement) this.#search(event.target.value);
    });
    this.#page.addEventListener("keydown", (event) => this.#handleKey(event));
  }

  show(result: Result): void {
    if (result === this.#result) return;
    this.#selection = this.#selections.get(result) ?? this.#continueFrom(this.#result, result);
    this.#selections.set(result, this.#selection);
    this.#result = result;
    this.#page.innerHTML = renderResult(this.#language, result).source;
    const { findings } = result.review;
    const { countBefore, query } = this.#selection;
    if (countBefore !== null) {
      const change = renderChange(this.#language, countBefore, findings.length);
      getElement("summary", HTMLParagraphElement).insertAdjacentHTML("afterbegin", change.source);
    }
    this.#enableCopy(result);
    if (findings.length === 0) return;
    if (!isShort(result.review)) getElement("search", HTMLInputElement).value = query;
    this.#update();
  }

  /** The same file again keeps the place in the list. */
  #continueFrom(earlier: Result | null, result: Result): Selection {
    if (!earlier || earlier.isExample || earlier.name !== result.name) return startSelection();
    const isLevelThere = result.review.findings.some(
      ({ finding }) => finding.level === this.#selection.level,
    );
    return {
      ...this.#selection,
      level: isLevelThere ? this.#selection.level : null,
      countBefore: earlier.review.findings.length,
    };
  }

  #enableCopy({ name, review }: Result): void {
    const texts = TEXTS[this.#language].copy;
    if (review.findings.length === 0) {
      const button = getElement("copy-review", HTMLButtonElement);
      enableCopyButton({ button, getText: () => reviewPrompt(name), getLabel: () => texts.review }, texts);
      return;
    }
    const button = getElement("copy-findings", HTMLButtonElement);
    const getText = (): string => findingsPrompt(name, this.#shown());
    enableCopyButton({ button, getText, getLabel: () => this.#copyLabel() }, texts);
    getElement("download-findings", HTMLButtonElement).addEventListener("click", () =>
      downloadFindings(this.#language, name, this.#shown()),
    );
  }

  // ---------------------------------------------------------------- what is shown

  #query(): string {
    return this.#selection.query.trim().toLowerCase();
  }

  /** The findings in the texts that have the searched words. */
  #found(): readonly LocatedFinding[] {
    const findings = this.#result?.review.findings ?? [];
    const query = this.#query();
    if (!query) return findings;
    return findings.filter(({ key, pair }) =>
      [key, pair?.english, pair?.macedonian].some((text) => text?.toLowerCase().includes(query)),
    );
  }

  #shown(): readonly LocatedFinding[] {
    const { level } = this.#selection;
    return this.#found().filter(({ finding }) => !level || finding.level === level);
  }

  #copyLabel(): string {
    const count = formatNumber(this.#language, this.#shown().length);
    return fill(TEXTS[this.#language].copy.findings, { count });
  }

  #update(): void {
    this.#updateCounts();
    const shown = this.#shown();
    if (this.#result && isShort(this.#result.review)) {
      getElement("texts", HTMLOListElement).innerHTML = renderByText(this.#language, shown).source;
      return;
    }
    const groups = groupByRule(shown);
    const found: RuleGroup = { id: FOUND, level: null, title: null, findings: shown };
    this.#groups = this.#query() && shown.length > 0 ? [found, ...groups] : groups;
    getElement("rules", HTMLDivElement).innerHTML = renderRules(this.#language, this.#groups).source;
    const { groupId, groupIndex } = this.#selection;
    const isStillThere = this.#groups.some((group) => group.id === groupId);
    const index = Math.min(groupIndex, this.#groups.length - 1);
    this.#chooseGroup(isStillThere ? groupId : (this.#groups[index]?.id ?? ""));
  }

  /** The counts follow the search, so that they always add up to the first one. */
  #updateCounts(): void {
    const found = this.#found();
    for (const button of this.#page.querySelectorAll<HTMLButtonElement>("[data-level]")) {
      const level = toLevel(button.dataset.level);
      const count = found.filter(({ finding }) => !level || finding.level === level).length;
      button.innerHTML = renderCount(this.#language, level, count).source;
      button.classList.toggle("none", count === 0);
      button.setAttribute("aria-pressed", String(level === this.#selection.level));
    }
    const isEmpty = this.#shown().length === 0;
    getElement("copy-findings", HTMLButtonElement).textContent = this.#copyLabel();
    getElement("copy-findings", HTMLButtonElement).disabled = isEmpty;
    getElement("download-findings", HTMLButtonElement).disabled = isEmpty;
  }

  // ---------------------------------------------------------------- one rule

  #chooseGroup(id: string): void {
    const index = this.#groups.findIndex((group) => group.id === id);
    this.#selection.groupId = id;
    this.#selection.groupIndex = Math.max(index, 0);
    const group = this.#groups[index];
    const next = this.#groups[index + 1] ?? null;
    const section = getElement("group", HTMLElement);
    section.innerHTML = (
      group ? renderGroup(this.#language, group, next) : renderNoMatch(this.#language)
    ).source;
    getElement("dock", HTMLDivElement).hidden = !group;
    if (group) {
      const dock = renderDock(this.#language, group, index + 1, this.#groups.length);
      getElement("open-rules", HTMLButtonElement).innerHTML = dock.source;
    }
    this.#highlightQuery(section);
    for (const button of this.#ruleButtons()) {
      const isChosen = button.dataset.group === id;
      button.setAttribute("aria-current", String(isChosen));
      button.tabIndex = isChosen ? 0 : -1;
      if (isChosen) scrollWithin(getElement("rules", HTMLDivElement), button);
    }
    for (const button of this.#page.querySelectorAll<HTMLButtonElement>("[data-turn]")) {
      button.disabled = !this.#groups[index + Number(button.dataset.turn)];
    }
  }

  /** The searched word can be in the folded part of a long text. */
  #highlightQuery(section: HTMLElement): void {
    const query = this.#query();
    highlight(query, section.querySelectorAll(".row [lang], .row code"));
    if (!query) return;
    for (const fold of section.querySelectorAll(".fold")) {
      const button = fold.closest(".row")?.querySelector<HTMLButtonElement>(".unfold");
      const isMatch = fold.textContent?.toLowerCase().includes(query);
      if (button?.getAttribute("aria-expanded") === "false" && isMatch) this.#unfold(button);
    }
  }

  #openGroup(id: string): void {
    this.#chooseGroup(id);
    this.#scrollToGroup();
  }

  /** A long rule can be scrolled far; the next one starts at its heading. */
  #scrollToGroup(): void {
    const section = getElement("group", HTMLElement);
    if (section.getBoundingClientRect().top < 0) section.scrollIntoView();
  }

  #ruleButtons(): HTMLButtonElement[] {
    return [...this.#page.querySelectorAll<HTMLButtonElement>("[data-group]")];
  }

  // ---------------------------------------------------------------- events

  #handleClick(target: Element): void {
    const button = target.closest("button");
    if (!button) return;
    const { level, group, turn, action } = button.dataset;
    if (level !== undefined) {
      this.#chooseLevel(toLevel(level));
    } else if (group !== undefined) {
      this.#openGroup(group);
      this.#toggleRules(false);
    } else if (turn !== undefined) {
      this.#turn(Number(turn), button);
    } else if (action === "unfold") {
      this.#unfold(button);
    } else if (action === "rules") {
      this.#toggleRules(button.getAttribute("aria-expanded") === "false");
    } else if (action === "clear-search") {
      const input = getElement("search", HTMLInputElement);
      input.value = "";
      this.#search("");
      input.focus();
    }
  }

  /** The open rule stays if it is of this level; otherwise the first one opens. */
  #chooseLevel(level: Level | null): void {
    this.#selection.level = level;
    this.#selection.groupIndex = 0;
    this.#update();
    if (this.#result && !isShort(this.#result.review)) this.#scrollToGroup();
  }

  #turn(step: number, button: HTMLButtonElement): void {
    const group = this.#groups[this.#selection.groupIndex + step];
    if (!group) return;
    const isInHeading = button.closest("#group .turn") !== null;
    const isInDock = button.closest(".dock") !== null;
    this.#openGroup(group.id);
    // The button that was used is gone with the earlier rule.
    if (isInDock) return;
    const same = this.#page.querySelector<HTMLButtonElement>(
      `#group .turn [data-turn="${step}"]:not(:disabled)`,
    );
    const target = isInHeading && same ? same : getElement("group", HTMLElement);
    target.focus({ preventScroll: true });
  }

  #unfold(button: HTMLButtonElement): void {
    const isOpen = button.closest(".row")?.classList.toggle("unfolded") ?? false;
    const { wholeText, shorterText } = TEXTS[this.#language].result;
    button.setAttribute("aria-expanded", String(isOpen));
    button.textContent = isOpen ? shorterText : wholeText;
  }

  /** In a narrow window the list of rules lies over the texts. */
  #toggleRules(isOpen: boolean): void {
    const button = this.#page.querySelector<HTMLButtonElement>("#open-rules");
    if (!button || button.getAttribute("aria-expanded") === String(isOpen)) return;
    button.setAttribute("aria-expanded", String(isOpen));
    const chosen = this.#ruleButtons()[this.#selection.groupIndex];
    if (isOpen) chosen?.focus();
    else button.focus({ preventScroll: true });
  }

  #search(query: string): void {
    this.#selection.query = query;
    this.#selection.groupId = "";
    this.#selection.groupIndex = 0;
    this.#update();
  }

  /** The list of rules is one stop for the Tab key; the arrows move inside it. */
  #handleKey(event: KeyboardEvent): void {
    if (event.key === "Escape") this.#toggleRules(false);
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    const isInRules = event.target instanceof HTMLElement && event.target.dataset.group !== undefined;
    if (!step || !isInRules) return;
    event.preventDefault();
    const next = this.#groups[this.#selection.groupIndex + step];
    if (!next) return;
    this.#openGroup(next.id);
    this.#ruleButtons()[this.#selection.groupIndex]?.focus({ preventScroll: true });
  }
}

function startSelection(): Selection {
  return { level: null, query: "", groupId: "", groupIndex: 0, countBefore: null };
}

function toLevel(value: string | undefined): Level | null {
  return LEVELS.find((level) => level === value) ?? null;
}

/**
 * Shows a rule in the list, without a movement of the page. The rule before it, or the heading of the level, comes
 * to the top, so that no line is cut there.
 */
function scrollWithin(list: HTMLElement, item: HTMLElement): void {
  const topOf = (element: Element): number =>
    element.getBoundingClientRect().top - list.getBoundingClientRect().top;
  const rules = item.closest("ul");
  const heading = rules?.parentElement?.querySelector("h2");
  const headingHeight = heading?.offsetHeight ?? 0;
  // At the start of the page the end of the list is still under the window.
  const visibleHeight = Math.min(list.clientHeight, window.innerHeight - list.getBoundingClientRect().top);
  if (topOf(item) >= headingHeight && topOf(item) + item.offsetHeight <= visibleHeight) return;
  const before = item.closest("li")?.previousElementSibling;
  if (before) list.scrollTop += topOf(before) - headingHeight;
  else if (rules?.parentElement) list.scrollTop += topOf(rules.parentElement);
  item.scrollIntoView({ block: "nearest" }); // the last rules cannot go up to the heading
}
