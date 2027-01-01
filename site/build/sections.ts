/** The sections under the first screen: the skill for agents, the glossary and the handbook. */

import { renderCorrection } from "../src/correction.ts";
import { type Html, html } from "../src/html.ts";
import { icon } from "../src/icons.ts";
import { GLOSSARY, HANDBOOK } from "../src/links.ts";
import { SKILL_PROMPT } from "../src/prompts.ts";
import { renderTerm } from "../src/term.ts";
import { formatNumber, type Language, plural, TEXTS } from "../src/text.ts";
import type { Glossary } from "./glossary.ts";
import type { MistakeTable } from "./handbook.ts";
import { APP_LINKS, type InstallCommand, installCommands } from "./install.ts";

export function renderAgent(language: Language): Html {
  const { agent, copy } = TEXTS[language];
  return html`
    <section class="agent" id="agent" aria-labelledby="agent-heading"><div class="wrap">
      <div>
        <h2 id="agent-heading">${agent.heading}</h2>
        <p class="fact">${agent.intro}</p>
      </div>
      <div>
        <h3>${agent.apps}</h3>
        <ul class="apps">${APP_LINKS.map(
          ({ app, link }) => html`
          <li><a class="outline" href="${link}">${icon("external")}${app}</a></li>`,
        )}</ul>
        <p class="fact">${agent.help}</p>
        <h3>${agent.commands}</h3>
        <ul class="commands">${installCommands(language).map((command, index) => renderCommand(language, command, index))}</ul>
        <h3>${agent.prompt}</h3>
        <div class="prompt">
          <pre lang="en">${SKILL_PROMPT}</pre>
          <button type="button" class="solid needs-script" data-copy aria-live="polite">${icon("copy")}<span class="label">${copy.button}</span></button>
        </div>
      </div>
    </div></section>`;
}

function renderCommand(language: Language, { agent, command }: InstallCommand, index: number): Html {
  const { copy } = TEXTS[language];
  return html`
          <li>
            <b id="agent-${index}">${agent}</b>
            <code lang="en">${command}</code>
            <button type="button" class="outline needs-script" data-copy aria-describedby="agent-${index}" aria-live="polite">${icon("copy")}<span class="label">${copy.button}</span></button>
          </li>`;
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
  return html`
    <section class="handbook" id="handbook" aria-labelledby="handbook-heading"><div class="wrap">
      <div>
        <h2 id="handbook-heading">${handbook.heading}</h2>
        <a class="more" href="${HANDBOOK[language]}">${handbook.link}${icon("external")}</a>
      </div>
      <div>
        <h3>${handbook.mistakes}</h3>
        <p class="fact">${source}</p>
        <ol class="mistakes">${mistakes.map(
          ({ wrong, right, projects: count }) => html`
          <li>${renderCorrection(wrong, right, "error")} <b>${formatNumber(language, count)}</b></li>`,
        )}</ol>
      </div>
    </div></section>`;
}
