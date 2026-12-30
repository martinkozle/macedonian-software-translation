/** The HTML of the page in one language. */

import { ACCEPTED_TYPES } from "../src/files.ts";
import { type Html, html } from "../src/html.ts";
import { GLOSSARY, HANDBOOK, NEW_ISSUE, REPOSITORY } from "../src/links.ts";
import { groupByText, NO_FILTER } from "../src/noted-texts.ts";
import { INSTALL_CLAUDE, INSTALL_OTHERS, SKILL_PROMPT } from "../src/prompts.ts";
import { renderLevelChoice, renderSummary, renderTexts } from "../src/report.ts";
import type { Review } from "../src/review.ts";
import { fill, type Language, TEXTS } from "../src/text.ts";

/** The browser itself refuses a request to another host. */
const CONTENT_SECURITY_POLICY = [
  "default-src 'none'",
  "script-src 'self'",
  "worker-src 'self'",
  "connect-src 'self'",
  "style-src 'self'",
  "font-src 'self'",
  "img-src 'self'",
  "base-uri 'none'",
  "form-action 'none'",
].join("; ");

/** Used by the first screen: the letters of the headings and of the marked texts. */
const FIRST_FONTS: Readonly<Record<Language, readonly string[]>> = {
  mk: ["source-sans-3-cyrillic-wght-normal", "source-serif-4-cyrillic-wght-normal"],
  en: ["source-sans-3-latin-wght-normal", "source-serif-4-cyrillic-wght-normal"],
};

const OTHER_LANGUAGE: Readonly<Record<Language, Language>> = { mk: "en", en: "mk" };

export function renderPage(language: Language, example: Review): Html {
  const text = TEXTS[language];
  const root = language === "mk" ? "" : "../";
  const otherPage = language === "mk" ? "en/" : "../";
  return html`<!doctype html>
<html lang="${language}">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="${CONTENT_SECURITY_POLICY}">
  <meta name="viewport" content="width=device-width">
  <title>${text.page.title}</title>
  <meta name="description" content="${text.page.description}">
  <meta name="color-scheme" content="light dark">
  <link rel="icon" href="${root}assets/icon.svg" type="image/svg+xml">
  <link rel="alternate" hreflang="${OTHER_LANGUAGE[language]}" href="${otherPage}">
  ${FIRST_FONTS[language].map((font) => html`<link rel="preload" as="font" type="font/woff2" href="${root}assets/fonts/${font}.woff2" crossorigin>`)}
  <link rel="stylesheet" href="${root}assets/style.css">
  <script type="module" src="${root}assets/main.js"></script>
</head>
<body>
<a class="skip" href="#content">${text.page.skipLink}</a>
<div class="sheet">
  <header>
    <h1>${text.page.title}</h1>
    <a class="language" href="${otherPage}" lang="${OTHER_LANGUAGE[language]}" hreflang="${OTHER_LANGUAGE[language]}">${text.page.otherLanguage}</a>
    <p class="intro">${text.page.intro}</p>
  </header>
  <main id="content">
    ${renderChecker(language)}
    ${renderExample(language, example, root)}
    ${renderAgent(language)}
    ${renderLinks(language)}
  </main>
  <footer>
    <p>${renderLicences(language)}</p>
  </footer>
</div>
</body>
</html>
`;
}

function renderChecker(language: Language): Html {
  const { choose, page } = TEXTS[language];
  return html`
    <section aria-labelledby="check-heading">
      <h2 id="check-heading">${choose.heading}</h2>
      <div id="drop-area">
        <p class="drop-line">
          <span class="drop-hint">${choose.drop}</span>
          <label class="button">
            <input id="files" type="file" multiple accept="${ACCEPTED_TYPES.join(",")}" aria-describedby="file-types">
            ${choose.button}
          </label>
        </p>
        <div id="file-types">
          <p>${fill(choose.oneFile, { formats: ".po, .xlf, .xliff, .tsv" })}</p>
          <p>${fill(choose.twoFiles, { formats: ".json, .arb, strings.xml" })}</p>
        </div>
      </div>
      <p id="state" role="status"></p>
      <p id="problem" hidden></p>
      <p class="aside">${choose.privacy}</p>
      <noscript><p>${page.needsScript}</p></noscript>
    </section>`;
}

function renderExample(language: Language, example: Review, root: string): Html {
  const { result, copy } = TEXTS[language];
  const texts = groupByText(example.findings);
  return html`
    <section id="result" aria-labelledby="result-heading">
      <h2 id="result-heading" tabindex="-1">${result.example}</h2>
      <div class="aside">
        <p id="summary">${renderSummary(language, example)}</p>
        <p id="example-files">${result.exampleFiles}
          <a href="${root}example/en.json" download>en.json</a>,
          <a href="${root}example/mk.json" download>mk.json</a></p>
      </div>
      <div id="result-tools">
        <fieldset id="levels">${renderLevelChoice(language, texts, NO_FILTER)}</fieldset>
        <label id="message-choice" hidden>${result.message} <select id="messages"></select></label>
        <p class="copy-findings">
          <button id="copy-findings" type="button" aria-live="polite">${copy.findings}</button>
          <span>${copy.findingsMeaning}</span>
        </p>
      </div>
      <div id="nothing" hidden></div>
      <ol id="texts">${renderTexts(language, texts)}</ol>
      <button id="more" type="button" hidden></button>
    </section>`;
}

function renderAgent(language: Language): Html {
  const { agent } = TEXTS[language];
  return html`
    <section aria-labelledby="agent-heading">
      <h2 id="agent-heading">${agent.heading}</h2>
      <p>${agent.intro}</p>
      <p class="aside">${agent.limits}</p>
      ${renderCopyable(language, agent.prompt, "copy-prompt", SKILL_PROMPT)}
      ${renderCopyable(language, agent.claude, "copy-claude", INSTALL_CLAUDE)}
      ${renderCopyable(language, agent.others, "copy-others", INSTALL_OTHERS)}
    </section>`;
}

function renderCopyable(language: Language, title: string, buttonId: string, content: string): Html {
  return html`
      <div class="copyable">
        <h3 id="${buttonId}-title">${title}</h3>
        <button id="${buttonId}" type="button" aria-live="polite" aria-describedby="${buttonId}-title">${TEXTS[language].copy.button}</button>
        <pre lang="en" tabindex="0" aria-labelledby="${buttonId}-title" role="region">${content}</pre>
      </div>`;
}

function renderLinks(language: Language): Html {
  const { links } = TEXTS[language];
  const targets = [
    { url: GLOSSARY, name: links.glossary, meaning: links.glossaryMeaning },
    { url: HANDBOOK[language], name: links.handbook, meaning: links.handbookMeaning },
    { url: REPOSITORY, name: links.repository, meaning: links.repositoryMeaning },
    { url: NEW_ISSUE, name: links.report, meaning: links.reportMeaning },
  ];
  return html`
    <section aria-labelledby="links-heading">
      <h2 id="links-heading">${links.heading}</h2>
      <dl class="links">
        ${targets.map(({ url, name, meaning }) => html`<div><dt><a href="${url}">${name}</a></dt><dd>${meaning}</dd></div>`)}
      </dl>
      <p class="aside">${links.honesty}</p>
    </section>`;
}

function renderLicences(language: Language): Html {
  const parts = [
    { name: "Pyodide", licence: "MPL-2.0", url: "https://github.com/pyodide/pyodide" },
    { name: "Source Serif 4", licence: "OFL-1.1", url: "https://github.com/adobe-fonts/source-serif" },
    { name: "Source Sans 3", licence: "OFL-1.1", url: "https://github.com/adobe-fonts/source-sans" },
  ];
  const [before = "", after = ""] = TEXTS[language].footer.licences.split("{parts}");
  const links = parts.map(
    ({ name, licence, url }, index) =>
      html`${index > 0 ? ", " : ""}<a href="${url}">${name}</a> (${licence})`,
  );
  return html`${before}${links}${after}`;
}
