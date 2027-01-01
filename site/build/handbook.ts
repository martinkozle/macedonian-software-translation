/** Reads the table of common mistakes from the handbook. */

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { REPOSITORY_ROOT } from "./paths.ts";

interface CommonMistake {
  readonly wrong: string;
  readonly right: string;
  /** In how many projects it occurs. */
  readonly projects: number;
}

export interface MistakeTable {
  /** How many projects were searched. */
  readonly projects: number;
  readonly mistakes: readonly CommonMistake[];
}

/** Such as "| Додади, Создади | Додај, Создај | reason | 29 |": the first word of each side is taken. */
const ROW = /^\| ([^|,]+)[^|]*\| ([^|,]+)[^|]*\|[^|]*\| (\d+) \|$/gm;

/** The most frequent mistake is the first. */
export function readMistakes(): MistakeTable {
  const guide = readFileSync(join(REPOSITORY_ROOT, "GUIDE.md"), "utf8");
  const projects = Number(/translations of (\d+) software projects/.exec(guide)?.[1]);
  const mistakes = [...guide.matchAll(ROW)].map(([, wrong = "", right = "", count = ""]) => ({
    wrong: wrong.trim(),
    right: right.trim(),
    projects: Number(count),
  }));
  if (!projects || mistakes.length === 0) throw new Error("GUIDE.md has no table of common mistakes");
  return { projects, mistakes: mistakes.toSorted((first, second) => second.projects - first.projects) };
}
