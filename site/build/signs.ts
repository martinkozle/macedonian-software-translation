/** Signs with their own colours or form: the mark of GitHub and the flags of the two languages. */

import { Html } from "../src/html.ts";
import type { Language } from "../src/text.ts";

/** From https://github.com/primer/octicons, MIT. */
export const GITHUB_MARK = new Html(
  '<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>',
);

/** North Macedonia and the United Kingdom; both flags are twice as wide as they are high. */
const FLAGS: Readonly<Record<Language, string>> = {
  mk: `<svg class="flag" viewBox="0 0 140 70" aria-hidden="true">
    <path fill="#d82126" d="M0 0h140v70H0z"/>
    <path fill="#f8e92e" d="M0 0h28l42 33.4L112 0h28L0 70h28l42-33.4L112 70h28zM63 0h14l-7 29.4zM63 70h14l-7-29.4zM0 28v14l70-7zM140 28v14l-70-7z"/>
    <circle cx="70" cy="35" r="11.25" fill="#f8e92e" stroke="#d82126" stroke-width="2.5"/>
  </svg>`,
  en: `<svg class="flag" viewBox="0 0 60 30" aria-hidden="true">
    <clipPath id="red-diagonals"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath>
    <path fill="#012169" d="M0 0h60v30H0z"/>
    <path stroke="#fff" stroke-width="6" d="m0 0 60 30m0-30L0 30"/>
    <path stroke="#c8102e" stroke-width="4" clip-path="url(#red-diagonals)" d="m0 0 60 30m0-30L0 30"/>
    <path stroke="#fff" stroke-width="10" d="M30 0v30M0 15h60"/>
    <path stroke="#c8102e" stroke-width="6" d="M30 0v30M0 15h60"/>
  </svg>`,
};

export function renderFlag(language: Language): Html {
  return new Html(FLAGS[language]);
}
