/** The example: a small translation with typical mistakes, the same one corrected, and what the checker says. */

import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { type LocatedFinding, parseReview, type Review } from "../src/review.ts";
import { SITE, SKILL } from "./paths.ts";

const FOLDER = join(SITE, "example");

/** By key. */
type Texts = Readonly<Record<string, string>>;

export interface Example {
  readonly wrong: Texts;
  readonly corrected: Texts;
  readonly review: Review;
}

/** Throws if the corrected texts have a mistake too, because the page says that they have none. */
export function readExample(): Example {
  const left = review("en.json", "mk.corrected.json").findings.map(describe);
  if (left.length > 0) throw new Error(`mk.corrected.json: ${left.join("; ")}`);
  return {
    wrong: readTexts("mk.json"),
    corrected: readTexts("mk.corrected.json"),
    review: review("en.json", "mk.json"),
  };
}

function readTexts(name: string): Texts {
  const content: unknown = JSON.parse(readFileSync(join(FOLDER, name), "utf8"));
  if (typeof content !== "object" || content === null) throw new TypeError(`${name} is not an object`);
  return Object.fromEntries(Object.entries(content).map(([key, value]) => [key, String(value)]));
}

function review(...names: readonly string[]): Review {
  const files = names.map((name) => join(FOLDER, name));
  const json = execFileSync("python3", ["-B", join(SITE, "bridge.py"), ...files], {
    encoding: "utf8",
    env: { ...process.env, PYTHONPATH: join(SKILL, "scripts") },
  });
  const result = parseReview(json);
  if ("problem" in result) throw new Error(result.problem.english);
  return result;
}

function describe({ key, finding }: LocatedFinding): string {
  return `${key}: ${finding.message.english}`;
}
