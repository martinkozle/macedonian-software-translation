/**
 * The HTML of a result: the head with the counts, and the findings by rule or by text.
 *
 * Every number counts the same thing: a finding in a text. A word that the glossary does not choose is one
 * finding in each text that has it, while `check.py` prints it once with the number of texts.
 */

import { renderCorrection, renderRuleTitle } from "./correction.ts";
import { type Html, html, NOTHING } from "./html.ts";
import { icon } from "./icons.ts";
import { isEndSignMissing } from "./marks.ts";
import { renderName } from "./panel.ts";
import { reviewPrompt } from "./prompts.ts";
import { type Finding, LEVELS, type Level, type LocatedFinding, type Review } from "./review.ts";
import { commonCorrections, groupByText, messageDetail, type RuleGroup } from "./rule-groups.ts";
import { fill, formatNumber, inLanguage, type Language, plural, sentenceCase, TEXTS } from "./text.ts";
import { renderMessage, renderRuleName, renderTextRow } from "./text-row.ts";

/** A checked translation. */
export interface Result {
  readonly name: string;
  readonly review: Review;
  readonly isExample: boolean;
}

/** Up to this many findings are shown on one page, text by text; more are grouped by rule. */
const FINDINGS_ON_ONE_PAGE = 30;

export function isShort(review: Review): boolean {
  return review.findings.length <= FINDINGS_ON_ONE_PAGE;
}

export function renderResult(language: Language, result: Result): Html {
  const { review } = result;
  const body = isShort(review) ? html`<ol id="texts" class="rows by-text"></ol>` : renderGrouped(language);
  return html`
    ${renderHead(language, result)}
    <main id="findings-content">
      ${review.findings.length === 0 ? renderNothing(language, result) : html`${renderFilter(language, review)}${body}`}
    </main>`;
}

// ---------------------------------------------------------------- head

function renderHead(language: Language, { name, review, isExample }: Result): Html {
  const { result, example } = TEXTS[language];
  const exports = html`
      <button type="button" id="download-findings" class="outline">${icon("download")}${result.download}</button>
      <button type="button" id="copy-findings" class="solid" aria-live="polite"></button>`;
  return html`
    <header class="result-head"><div class="wrap">
      <button type="button" class="outline back" data-action="home">${icon("left")}<span>${result.home}</span></button>
      <div class="result-name">
        <h1 id="result-heading" tabindex="-1">${isExample ? example.report : renderName(name)}</h1>
        <p id="summary">${summarize(language, review)}</p>
      </div>
      <button type="button" class="outline other" data-action="choose-file">${icon("file")}<span>${result.another}</span></button>
      ${review.findings.length > 0 ? exports : NOTHING}
    </div></header>`;
}

/** Findings about a key or a header have no text, and are not counted here. */
export function summarize(language: Language, review: Review): string {
  const { result } = TEXTS[language];
  const texts = groupByText(review.findings.filter(({ pair }) => pair)).length;
  const forms =
    texts > 0
      ? { one: result.found_one, other: result.found_other }
      : { one: result.checked_one, other: result.checked_other };
  const checked = fill(plural(language, review.checked, forms), { texts: formatNumber(language, texts) });
  if (review.untranslated === 0) return checked;
  const count = formatNumber(language, review.untranslated);
  return `${checked}, ${fill(result.untranslated, { count })}`;
}

/** What a correction changed, if the same file was checked before. */
export function renderChange(language: Language, before: number, now: number): Html {
  return html`<b class="change-of-count">${formatNumber(language, before)}${icon("arrow")}${formatNumber(language, now)}</b>`;
}

/** The counts are also the filter. */
function renderFilter(language: Language, review: Review): Html {
  const present = LEVELS.filter((level) => review.findings.some(({ finding }) => finding.level === level));
  return html`
    <div class="filter"><div class="wrap">
      <div class="levels" role="group" aria-label="${TEXTS[language].result.filter}">
        ${[null, ...present].map(
          (level) => html`
        <button type="button" class="${level ?? "all"}" data-level="${level ?? ""}" aria-pressed="${level ? "false" : "true"}"></button>`,
        )}
      </div>
    </div></div>`;
}

/** Such as "858 findings". */
export function renderCount(language: Language, level: Level | null, count: number): Html {
  const { result } = TEXTS[language];
  const key = level ?? "all";
  const name = plural(language, count, { one: result[`${key}_one`], other: result[`${key}_other`] });
  return html`<b>${formatNumber(language, count)}</b> ${name}`;
}

// ---------------------------------------------------------------- findings by text

export function renderByText(language: Language, findings: readonly LocatedFinding[]): Html {
  return html`${groupByText(findings).map((group) =>
    renderTextRow(language, {
      findings: group,
      notes: renderMessages(language, group),
      hasCorrections: true,
    }),
  )}`;
}

function renderMessages(language: Language, findings: readonly LocatedFinding[]): Html {
  return html`<ul>${findings.map(({ finding }) => html`<li class="${finding.level}">${renderMessage(language, inLanguage(language, finding.message))}</li>`)}</ul>`;
}

// ---------------------------------------------------------------- findings by rule

function renderGrouped(language: Language): Html {
  const { result } = TEXTS[language];
  return html`
    <div class="grouped wrap">
      <nav class="rail" aria-label="${result.rules}">
        <label class="search">${icon("search")}<input type="search" id="search" placeholder="${result.search}" aria-label="${result.search}"></label>
        <div id="rules"></div>
      </nav>
      <section id="group" tabindex="-1" aria-labelledby="group-title"></section>
      <div id="dock" class="dock">
        <button type="button" id="open-rules" data-action="rules" aria-expanded="false" aria-controls="rules"></button>
        ${renderTurnButtons(language)}
      </div>
    </div>`;
}

function renderTurnButtons(language: Language): Html {
  const { result } = TEXTS[language];
  return html`
        <div class="turn">
          <button type="button" data-turn="-1" aria-label="${result.previousRule}">${icon("left")}</button>
          <button type="button" data-turn="1" aria-label="${result.nextRule}">${icon("right")}</button>
        </div>`;
}

export function renderRules(language: Language, groups: readonly RuleGroup[]): Html {
  const { result } = TEXTS[language];
  return html`${splitByLevel(groups).map(
    ({ level, own }) => html`
    <section>${
      level
        ? html`<h2 class="${level}">${sentenceCase(result[`${level}_other`])}<span>${formatNumber(
            language,
            own.reduce((sum, { findings }) => sum + findings.length, 0),
          )}</span></h2>
    <p>${result[`${level}Meaning`]}</p>`
        : NOTHING
    }
    <ul>${own.map(
      (group) => html`
      <li><button type="button" data-group="${group.id}" tabindex="-1">
        <span>${renderGroupTitle(language, group)}</span>${renderSize(language, group)}
      </button></li>`,
    )}</ul></section>`,
  )}`;
}

/** In a narrow window this opens the list of rules. */
export function renderDock(language: Language, group: RuleGroup, position: number, total: number): Html {
  const place = fill(TEXTS[language].result.position, {
    number: formatNumber(language, position),
    total: formatNumber(language, total),
  });
  return html`${icon("list")}<span><small>${place}</small><span class="title ${group.level ?? "all"}">${renderGroupTitle(language, group)}</span></span>${renderSize(language, group)}`;
}

export function renderGroup(language: Language, group: RuleGroup, next: RuleGroup | null): Html {
  const corrections = group.title && group.level !== "term" ? commonCorrections(group) : [];
  const isTerm = group.title !== null && group.level === "term";
  // The correction in the heading says it already.
  const shared = corrections.length > 0 ? "" : sharedDetail(language, group);
  const renderRow = (located: LocatedFinding): Html =>
    renderTextRow(language, {
      findings: [located],
      notes: renderNote(language, located.finding, group.title !== null, shared === null),
      hasCorrections: corrections.length === 0 && !isTerm,
    });
  const rows = group.level ? html`${group.findings.map(renderRow)}` : renderByText(language, group.findings);
  return html`
    <header class="${group.level ?? "all"}">
      <h2 id="group-title">${renderGroupTitle(language, group)}</h2>
      ${renderSize(language, group)}
      ${renderTurnButtons(language)}
    </header>
    ${corrections.length > 0 && group.level ? renderCorrections(language, corrections, group.level) : NOTHING}
    ${shared ? html`<p class="detail">${renderMessage(language, sentenceCase(shared))}</p>` : NOTHING}
    <ol class="rows">${rows}</ol>
    ${next ? renderNext(language, next) : NOTHING}`;
}

/** Under a text: the name of the rule, if the heading does not have it, and what is special here. */
function renderNote(language: Language, finding: Finding, isNamed: boolean, hasDetail: boolean): Html {
  const detail = hasDetail ? sentenceCase(messageDetail(finding, messageKey(language))) : "";
  // What is missing is in no place of the text, so it stands out here.
  const isMissing = finding.missing !== "" && !isEndSignMissing(finding);
  const text = detail
    ? html`<p${isMissing ? html` class="missing ${finding.level}"` : NOTHING}>${renderMessage(language, detail)}</p>`
    : NOTHING;
  // The message about a glossary word names both words, as its title does.
  if (isNamed || finding.level === "term") return text;
  return html`<p class="rule">${renderRuleName(language, finding.rule)}</p>${text}`;
}

function renderCorrections(
  language: Language,
  corrections: ReturnType<typeof commonCorrections>,
  level: Level,
): Html {
  return html`
    <ul class="corrections">${corrections.map(
      ({ wrong, right, count }) => html`
      <li>${renderCorrection(wrong, right, level)}${corrections.length > 1 ? html` <small>${formatNumber(language, count)}</small>` : NOTHING}</li>`,
    )}</ul>`;
}

function renderNext(language: Language, next: RuleGroup): Html {
  return html`
    <button type="button" class="next" data-turn="1">
      <small>${TEXTS[language].result.nextRule}</small>
      <span>${renderGroupTitle(language, next)}</span>${icon("arrow")}
    </button>`;
}

/** The message, if it is the same for all findings and says more than the title; null if they differ. */
function sharedDetail(language: Language, group: RuleGroup): string | null {
  if (!group.title) return null;
  const details = new Set(group.findings.map(({ finding }) => messageDetail(finding, messageKey(language))));
  const [detail = ""] = details;
  return details.size === 1 ? detail : null;
}

function renderGroupTitle(language: Language, group: RuleGroup): Html {
  if (group.title && group.level) return renderRuleTitle(inLanguage(language, group.title), group.level);
  const { result } = TEXTS[language];
  if (!group.level) {
    const texts = groupByText(group.findings).length;
    const found = { one: result.texts_one, other: result.texts_other };
    return html`${plural(language, texts, found)}, ${renderCount(language, null, group.findings.length)}`;
  }
  return html`${group.level === "term" ? result.singleTerms : result.single}`;
}

/** The number of findings of a rule. The title of a search has its numbers already. */
function renderSize(language: Language, { level, findings }: RuleGroup): Html {
  return level ? html`<span class="count">${formatNumber(language, findings.length)}</span>` : NOTHING;
}

export function renderNoMatch(language: Language): Html {
  const { result } = TEXTS[language];
  return html`
    <div class="empty">
      <p id="group-title">${result.noMatch}</p>
      <button type="button" class="outline" data-action="clear-search">${result.clearSearch}</button>
    </div>`;
}

function messageKey(language: Language): "english" | "macedonian" {
  return language === "mk" ? "macedonian" : "english";
}

function splitByLevel(groups: readonly RuleGroup[]): { level: Level | null; own: RuleGroup[] }[] {
  return [null, ...LEVELS]
    .map((level) => ({ level, own: groups.filter((group) => group.level === level) }))
    .filter(({ own }) => own.length > 0);
}

// ---------------------------------------------------------------- nothing found

/** A drawn file with a list of what was checked, and what was not. */
function renderNothing(language: Language, { name }: Result): Html {
  const { result, copy } = TEXTS[language];
  const checked = [result.spelling, result.placeholders, result.punctuation, result.terms];
  return html`
    <div class="nothing wrap">
      <div class="page checked">
        ${renderName(name)}
        <ul aria-label="${result.checkedParts}">
          ${checked.map((part) => html`<li>${icon("check")}${part}</li>`)}
          <li class="not"><i></i>${result.meaning} <small>${result.notChecked}</small></li>
        </ul>
      </div>
      <div>
        <h2>${result.nothing}</h2>
        <p>${result.nothingMeaning}</p>
        <button type="button" id="copy-review" class="solid" aria-live="polite">${copy.review}</button>
        <details>
          <summary class="text-button">${result.prompt}</summary>
          <pre lang="en">${reviewPrompt(name)}</pre>
        </details>
      </div>
    </div>`;
}
