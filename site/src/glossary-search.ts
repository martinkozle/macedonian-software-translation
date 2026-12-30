/** The glossary on the first page: the search and the whole list. The terms are loaded when they are needed. */

import { getElement } from "./elements.ts";
import { html } from "./html.ts";
import { renderTerm, type Term } from "./term.ts";
import { type Language, plural, TEXTS } from "./text.ts";

/** More terms than this are smaller, in a list that scrolls. */
const LARGE_TERMS = 6;

export function enableGlossarySearch(language: Language): void {
  const { glossary } = TEXTS[language];
  const input = getElement("glossary-search", HTMLInputElement);
  const list = getElement("terms", HTMLUListElement);
  const count = getElement("term-count", HTMLParagraphElement);
  const all = getElement("all-terms", HTMLButtonElement);
  const start = { list: list.innerHTML, count: count.textContent };
  let loading: Promise<readonly Term[]> | null = null;
  let isWhole = false;

  /** Null stands for the few terms that the page has at the start. */
  const show = (terms: readonly Term[] | null): void => {
    const isLong = terms !== null && terms.length > LARGE_TERMS;
    list.innerHTML = terms ? html`${terms.map((term) => renderTerm(language, term))}`.source : start.list;
    list.classList.toggle("long", isLong);
    list.tabIndex = isLong ? 0 : -1; // what scrolls has to be reached with the keyboard
    list.scrollTop = 0;
  };

  const update = async (): Promise<void> => {
    loading ??= loadTerms();
    const terms = await loading;
    const query = input.value.trim().toLowerCase();
    all.hidden = query !== "";
    all.textContent = isWhole ? glossary.fewer : glossary.all;
    all.setAttribute("aria-expanded", String(isWhole));
    if (query) {
      const found = findTerms(terms, query);
      show(found);
      count.textContent = plural(language, found.length, {
        one: glossary.found_one,
        other: glossary.found_other,
      });
      return;
    }
    show(isWhole ? terms : null);
    count.textContent = start.count;
  };

  input.addEventListener("focus", () => {
    loading ??= loadTerms();
  });
  input.addEventListener("input", () => void update());
  all.addEventListener("click", () => {
    isWhole = !isWhole;
    void update();
  });
}

async function loadTerms(): Promise<readonly Term[]> {
  const response = await fetch(new URL("glossary.json", import.meta.url));
  return response.json();
}

/** The nearest first: the same word, then words that start with the query, then the others. */
function findTerms(terms: readonly Term[], query: string): Term[] {
  const rank = ({ english, macedonian, rejected }: Term): number => {
    const names = [english, macedonian].map((name) => name.toLowerCase());
    if (names.includes(query)) return 0;
    if (names.some((name) => name.startsWith(query))) return 1;
    if (names.some((name) => name.includes(query))) return 2;
    return rejected.some((word) => word.toLowerCase().includes(query)) ? 3 : Number.POSITIVE_INFINITY;
  };
  return terms
    .map((term) => ({ term, rank: rank(term) }))
    .filter((candidate) => Number.isFinite(candidate.rank))
    .sort((first, second) => first.rank - second.rank)
    .map(({ term }) => term);
}
