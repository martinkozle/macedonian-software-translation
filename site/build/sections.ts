/** The sections under the first screen: the skill for agents, the glossary and the handbook. */

import { renderCorrection } from "../src/correction.ts";
import { type Html, html, NOTHING } from "../src/html.ts";
import { icon } from "../src/icons.ts";
import { GLOSSARY, HANDBOOK } from "../src/links.ts";
import { INSTALL_CLAUDE, INSTALL_NPX, SKILL_PROMPT } from "../src/prompts.ts";
import { renderTerm } from "../src/term.ts";
import { fill, formatNumber, type Language, plural, TEXTS } from "../src/text.ts";
import type { Glossary } from "./glossary.ts";
import type { MistakeTable } from "./handbook.ts";

/** So many mistakes are shown large; the others are a list. */
const LARGE_MISTAKES = 3;

/** The names of the products are the same in both languages. */
const PRODUCTS = { claude: "Claude Code", npx: "npx skills" } as const;

export function renderAgent(language: Language): Html {
  const { agent, copy } = TEXTS[language];
  const ways = [
    { id: "prompt", name: agent.prompt, content: SKILL_PROMPT },
    { id: "claude", name: PRODUCTS.claude, content: INSTALL_CLAUDE },
    { id: "npx", name: PRODUCTS.npx, content: INSTALL_NPX },
  ];
  const renderTab = ({ id, name }: (typeof ways)[number], index: number): Html => {
    const isFirst = index === 0;
    return html`<button type="button" role="tab" id="tab-${id}" aria-controls="way-${id}" aria-selected="${String(isFirst)}" tabindex="${isFirst ? 0 : -1}">${name}</button>`;
  };
  const renderWay = ({ id, content }: (typeof ways)[number], index: number): Html => html`
          <div class="way ${id}" role="tabpanel" id="way-${id}" aria-labelledby="tab-${id}" tabindex="0"${index > 0 ? html` data-closed` : NOTHING}>
            <pre lang="en">${content}</pre>
            <button type="button" class="solid needs-script" data-copy aria-live="polite">${copy.button}</button>
          </div>`;
  return html`
    <section class="agent" id="agent" aria-labelledby="agent-heading"><div class="wrap">
      <div>
        <h2 id="agent-heading">${agent.heading}</h2>
        <p class="fact">${agent.intro}</p>
      </div>
      <div>
        <div class="tabs needs-script" role="tablist" aria-label="${agent.choice}">${ways.map(renderTab)}</div>
        ${ways.map(renderWay)}
      </div>
    </div></section>`;
}

export function renderGlossary(language: Language, { terms, samples }: Glossary): Html {
  const { glossary } = TEXTS[language];
  const count = plural(language, terms.length, { one: glossary.size_one, other: glossary.size_other });
  return html`
    <section class="glossary" id="glossary" aria-labelledby="glossary-heading"><div class="wrap">
      <div>
        <h2 id="glossary-heading">${glossary.heading}</h2>
        <label class="search needs-script">${icon("search")}<input type="search" id="glossary-search" placeholder="${glossary.search}" aria-label="${glossary.search}" autocomplete="off"></label>
        <p id="term-count" class="fact" role="status">${count}</p>
        <button type="button" id="all-terms" class="outline needs-script" aria-controls="terms" aria-expanded="false">${glossary.all}</button>
        <noscript><a class="more" href="${GLOSSARY}">${glossary.link}${icon("external")}</a></noscript>
      </div>
      <ul id="terms" class="terms" aria-labelledby="glossary-heading">
        ${samples.map((term) => renderTerm(language, term))}
      </ul>
    </div></section>`;
}

export function renderHandbook(language: Language, { projects, mistakes }: MistakeTable): Html {
  const { handbook } = TEXTS[language];
  const source = plural(language, projects, { one: handbook.source_one, other: handbook.source_other });
  const large = mistakes.slice(0, LARGE_MISTAKES).map(({ wrong, right, projects: count }) => {
    const share = fill(handbook.share, {
      count: formatNumber(language, count),
      total: formatNumber(language, projects),
    });
    return html`
        <li>${renderCorrection(wrong, right, "error")}${renderProjects(count, projects)}<p>${share}</p></li>`;
  });
  const small = mistakes.slice(LARGE_MISTAKES).map(
    ({ wrong, right, projects: count }) => html`
        <li>${renderCorrection(wrong, right, "error")} <b>${formatNumber(language, count)}</b></li>`,
  );
  return html`
    <section class="handbook" id="handbook" aria-labelledby="handbook-heading"><div class="wrap">
      <header>
        <h2 id="handbook-heading">${handbook.heading}</h2>
        <a class="more" href="${HANDBOOK[language]}">${handbook.link}${icon("external")}</a>
      </header>
      <h3>${handbook.mistakes}</h3>
      <p class="fact">${source}</p>
      <ol class="large">${large}</ol>
      <ol class="small" start="${LARGE_MISTAKES + 1}">${small}</ol>
    </div></section>`;
}

/** One square for each project; those with the mistake are full. */
function renderProjects(count: number, total: number): Html {
  const [columns, cell, side] = [26, 10, 8];
  const squares = Array.from(
    { length: total },
    (_, index) =>
      html`<rect${index < count ? html` class="full"` : NOTHING} x="${(index % columns) * cell}" y="${Math.floor(index / columns) * cell}" width="${side}" height="${side}" rx="1.5"/>`,
  );
  const height = Math.ceil(total / columns) * cell - (cell - side);
  return html`<svg class="projects" viewBox="0 0 ${columns * cell - (cell - side)} ${height}" aria-hidden="true">${squares}</svg>`;
}
