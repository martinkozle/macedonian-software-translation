/** Reads the terms from the table of the skill, for the first page and for the search in it. */

import { readFileSync } from "node:fs";
import { join } from "node:path";
import type { Term } from "../src/term.ts";
import { TEXTS } from "../src/text.ts";
import { SKILL } from "./paths.ts";

export interface Glossary {
  readonly terms: readonly Term[];
  readonly samples: readonly Term[];
}

/** Common words, for which another word is often used. */
const SAMPLES = [
  { english: "download", partOfSpeech: "verb" },
  { english: "browser", partOfSpeech: "noun" },
  { english: "password", partOfSpeech: "noun" },
  { english: "save", partOfSpeech: "verb" },
  { english: "plugin", partOfSpeech: "noun" },
  { english: "screenshot", partOfSpeech: "noun" },
] as const;

export function readGlossary(): Glossary {
  const [, ...lines] = readFileSync(join(SKILL, "references/terms.tsv"), "utf8").trimEnd().split("\n");
  const terms = lines.map((line) => {
    const [english = "", partOfSpeech = "", macedonian = "", never = "", sense = ""] = line.split("\t");
    if (!isPartOfSpeech(partOfSpeech)) throw new Error(`the page has no name for "${partOfSpeech}"`);
    return { english, partOfSpeech, macedonian, rejected: never ? never.split("; ") : [], sense };
  });
  const samples = SAMPLES.map(({ english, partOfSpeech }) => {
    const term = terms.find(
      (candidate) => candidate.english === english && candidate.partOfSpeech === partOfSpeech,
    );
    if (!term?.rejected.length) throw new Error(`terms.tsv no longer has a wrong word for "${english}"`);
    return { ...term, sense: "" }; // the first look needs only the words
  });
  return { terms, samples };
}

function isPartOfSpeech(name: string): name is Term["partOfSpeech"] {
  return name in TEXTS.en.glossary.partsOfSpeech;
}
