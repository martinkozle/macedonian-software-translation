/** The result of the checker, as `bridge.py` gives it. */

export const LEVELS = ["error", "warning", "term"] as const;
export type Level = (typeof LEVELS)[number];

export interface Message {
  readonly english: string;
  readonly macedonian: string;
}

export interface Finding {
  readonly level: Level;
  readonly message: Message;
  /** The title of the rule, the same for all its findings. For a word from the glossary: „фајл → датотека“. */
  readonly rule: Message;
  /** The wrong piece of the Macedonian text; empty if something is missing. */
  readonly fragment: string;
  /** The correct form of the fragment; empty if the checker is not certain. */
  readonly suggestion: string;
  /** The piece of the English text that the translation lacks. */
  readonly missing: string;
}

export interface TextPair {
  readonly key: string;
  readonly english: string;
  readonly macedonian: string;
}

export interface LocatedFinding {
  readonly key: string;
  readonly finding: Finding;
  /** Null for a finding about the whole file. */
  readonly pair: TextPair | null;
}

export interface Review {
  readonly checked: number;
  readonly untranslated: number;
  readonly findings: readonly LocatedFinding[];
}

/** The files cannot be read; the message is for the visitor. */
export interface Problem {
  readonly problem: Message;
}

export function parseReview(json: string): Review | Problem {
  const value: unknown = JSON.parse(json);
  if (isReview(value) || isProblem(value)) return value;
  throw new TypeError("bridge.py gave something that is not a review");
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function isReview(value: unknown): value is Review {
  return (
    isRecord(value) &&
    typeof value.checked === "number" &&
    typeof value.untranslated === "number" &&
    Array.isArray(value.findings) &&
    value.findings.every(isLocatedFinding)
  );
}

function isProblem(value: unknown): value is Problem {
  return isRecord(value) && isMessage(value.problem);
}

function isLocatedFinding(value: unknown): value is LocatedFinding {
  return (
    isRecord(value) &&
    typeof value.key === "string" &&
    isFinding(value.finding) &&
    (value.pair === null || isTextPair(value.pair))
  );
}

function isFinding(value: unknown): value is Finding {
  return (
    isRecord(value) &&
    LEVELS.some((level) => level === value.level) &&
    isMessage(value.message) &&
    isMessage(value.rule) &&
    typeof value.fragment === "string" &&
    typeof value.suggestion === "string" &&
    typeof value.missing === "string"
  );
}

function isMessage(value: unknown): value is Message {
  return isRecord(value) && typeof value.english === "string" && typeof value.macedonian === "string";
}

function isTextPair(value: unknown): value is TextPair {
  return (
    isRecord(value) &&
    typeof value.key === "string" &&
    typeof value.english === "string" &&
    typeof value.macedonian === "string"
  );
}
