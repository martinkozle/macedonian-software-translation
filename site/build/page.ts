/** The HTML of the page in one language. */

import { ACCEPTED_TYPES } from "../src/files.ts";
import { type Html, html } from "../src/html.ts";
import { icon } from "../src/icons.ts";
import { NEW_ISSUE, REPOSITORY } from "../src/links.ts";
import { renderPanel } from "../src/panel.ts";
import { type Language, TEXTS } from "../src/text.ts";
import type { Example } from "./example.ts";
import type { Glossary } from "./glossary.ts";
import type { MistakeTable } from "./handbook.ts";
import { renderPicture } from "./picture.ts";
import { renderAgent, renderGlossary, renderHandbook } from "./sections.ts";

/** What the build reads from the repository for the page. */
export interface PageContent {
  readonly example: Example;
  readonly glossary: Glossary;
  readonly mistakes: MistakeTable;
}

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

/** Used by the first screen: the headings and the texts of the app in the picture. */
const FIRST_FONTS: Readonly<Record<Language, readonly string[]>> = {
  mk: ["commissioner-cyrillic-wght-normal", "wix-madefor-text-cyrillic-wght-normal"],
  en: ["commissioner-latin-wght-normal", "wix-madefor-text-cyrillic-wght-normal"],
};

const OTHER_LANGUAGE: Readonly<Record<Language, Language>> = { mk: "en", en: "mk" };

export function renderPage(language: Language, content: PageContent): Html {
  const text = TEXTS[language];
  const root = language === "mk" ? "" : "../";
  return html`<!doctype html>
<html lang="${language}">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="${CONTENT_SECURITY_POLICY}">
  <meta name="viewport" content="width=device-width">
  <title>${text.page.title}</title>
  <meta name="description" content="${text.page.description}">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#ffcb05" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#16150f" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="${root}assets/icon.svg" type="image/svg+xml">
  <link rel="alternate" hreflang="${OTHER_LANGUAGE[language]}" href="${otherPage(language)}">
  ${FIRST_FONTS[language].map((font) => html`<link rel="preload" as="font" type="font/woff2" href="${root}assets/fonts/${font}.woff2" crossorigin>`)}
  <link rel="stylesheet" href="${root}assets/style.css">
  <script type="module" src="${root}assets/main.js"></script>
</head>
<body>
<a class="skip" href="#content">${text.page.skipLink}</a>
<div id="home">
  <div class="first"><div class="wrap">
    ${renderHeader(language)}
    <main id="content" tabindex="-1">
      <section id="panel" class="panel" data-state="empty" aria-labelledby="panel-heading">${renderPanel(language, { kind: "empty", isLoaded: false })}
        <noscript><p>${text.page.needsScript}</p></noscript></section>
      ${renderPicture(language, content.example)}
    </main>
  </div></div>
  ${renderAgent(language)}
  ${renderGlossary(language, content.glossary)}
  ${renderHandbook(language, content.mistakes)}
</div>
<div id="result" hidden>
  <div id="notice" class="notice"></div>
  <div id="findings"></div>
</div>
<footer><div class="wrap">
  <p>${text.footer.honesty} <a href="${NEW_ISSUE}">${text.footer.report}</a></p>
  <p>${renderLicences()}</p>
</div></footer>
<div class="drop-target" aria-hidden="true"><i></i><p>${text.panel.release}</p></div>
<p id="status" class="hidden" role="status"></p>
<input id="files" type="file" multiple hidden accept="${ACCEPTED_TYPES.join(",")}">
</body>
</html>
`;
}

function renderHeader(language: Language): Html {
  const { page, nav } = TEXTS[language];
  const other = OTHER_LANGUAGE[language];
  return html`
    <header>
      <h1>${page.title}</h1>
      <nav aria-label="${nav.label}">
        <a href="#glossary">${nav.glossary}</a>
        <a href="#handbook">${nav.handbook}</a>
        <a href="${REPOSITORY}">GitHub${icon("external")}</a>
        <a class="language" href="${otherPage(language)}" lang="${other}" hreflang="${other}">${page.otherLanguage}</a>
      </nav>
      <p>${page.description}</p>
    </header>`;
}

function otherPage(language: Language): string {
  return language === "mk" ? "en/" : "../";
}

function renderLicences(): Html {
  const parts = [
    { name: "Pyodide", licence: "MPL-2.0", url: "https://github.com/pyodide/pyodide" },
    { name: "Commissioner", licence: "OFL-1.1", url: "https://github.com/kosbarts/Commissioner" },
    { name: "Wix Madefor", licence: "OFL-1.1", url: "https://github.com/wix-incubator/wixmadefor" },
    { name: "IBM Plex", licence: "OFL-1.1", url: "https://github.com/IBM/plex" },
  ];
  return html`${parts.map(
    ({ name, licence, url }, index) =>
      html`${index > 0 ? ", " : ""}<a href="${url}">${name}</a> (${licence})`,
  )}`;
}
