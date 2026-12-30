/** The checker as people run it on the command line, to compare the page with it. */

import { spawnSync } from "node:child_process";
import { join } from "node:path";

const CHECK = join(import.meta.dirname, "../../skills/macedonian-software-translation/scripts/check.py");

export interface CommandLineResult {
  /** One line per error or warning: "error: key: message". */
  readonly findings: readonly string[];
  readonly texts: number;
  readonly errors: number;
  readonly warnings: number;
  readonly words: number;
}

export function runCheck(...files: readonly string[]): CommandLineResult {
  const { stdout, stderr } = spawnSync("python3", ["-B", CHECK, ...files], { encoding: "utf8" });
  const counts = /(\d+) texts checked, (\d+) errors, (\d+) warnings, (\d+) words/.exec(stderr);
  if (!counts) throw new Error(`check.py gave no summary: ${stderr}`);
  const [texts = 0, errors = 0, warnings = 0, words = 0] = counts.slice(1).map(Number);
  const findings = stdout.split("\n").filter((line) => /^(error|warning): /.test(line));
  return { findings, texts, errors, warnings, words };
}
