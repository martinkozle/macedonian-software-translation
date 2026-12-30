/** Cuts the two texts of a pair into pieces and marks those that the findings are about. */

import { type Finding, LEVELS, type Level, type TextPair } from "./review.ts";

export type Piece =
  | { readonly kind: "plain"; readonly text: string }
  | { readonly kind: "mark"; readonly text: string; readonly level: Level; readonly suggestion: string }
  /** Spaces at the start or the end, which have to be made visible. */
  | { readonly kind: "space"; readonly text: string; readonly level: Level }
  /** The place of a sign or a space that is missing at the start or the end; for a space the text is empty. */
  | { readonly kind: "gap"; readonly text: string; readonly level: Level };

interface Mark {
  readonly kind: "mark" | "space";
  readonly start: number;
  readonly end: number;
  readonly level: Level;
  readonly suggestion: string;
}

const FINAL_SIGN = /^(?:[.?!:…]|\.\.\.)$/;
const LETTER_OR_DIGIT = /[\p{L}\p{N}_]/u;

export function markMacedonian(pair: TextPair, findings: readonly Finding[]): Piece[] {
  const { macedonian, english } = pair;
  const marks = findings.flatMap((finding) =>
    findMarks(macedonian, finding.fragment, finding.level, finding.suggestion),
  );
  const gaps = findings
    .filter((finding) => isEndSignMissing(finding))
    .map((finding): Piece => ({ kind: "gap", text: finding.missing, level: finding.level }));
  return [...markAll(macedonian, english, marks, levelOfSpaces(findings)), ...gaps];
}

export function markEnglish(pair: TextPair, findings: readonly Finding[]): Piece[] {
  const { macedonian, english } = pair;
  const marks = findings.flatMap((finding) => findMarks(english, finding.missing, finding.level, ""));
  return markAll(english, macedonian, marks, levelOfSpaces(findings));
}

/** The place of a sign at the end is known, that of a placeholder or a tag is not. */
export function isEndSignMissing(finding: Finding): boolean {
  return FINAL_SIGN.test(finding.missing);
}

/** The level of the finding that the spaces at the edges differ. It has no fragment and nothing missing. */
function levelOfSpaces(findings: readonly Finding[]): Level | null {
  return findings.find((finding) => !finding.fragment && !finding.missing)?.level ?? null;
}

function markAll(text: string, other: string, marks: readonly Mark[], spaces: Level | null): Piece[] {
  if (!spaces) return cut(text, marks);
  const start = startSpaces(text) - startSpaces(other);
  const end = endSpaces(text) - endSpaces(other);
  const gap: Piece = { kind: "gap", text: "", level: spaces };
  const space = { kind: "space", level: spaces, suggestion: "" } as const;
  const extra: Mark[] = [];
  if (start > 0) extra.push({ ...space, start: 0, end: startSpaces(text) });
  if (end > 0) extra.push({ ...space, start: text.length - endSpaces(text), end: text.length });
  return [...(start < 0 ? [gap] : []), ...cut(text, [...marks, ...extra]), ...(end < 0 ? [gap] : [])];
}

function startSpaces(text: string): number {
  return text.length - text.trimStart().length;
}

function endSpaces(text: string): number {
  return text.length - text.trimEnd().length;
}

function findMarks(text: string, fragment: string, level: Level, suggestion: string): Mark[] {
  return findFragment(text, fragment).map((start) => ({
    kind: "mark",
    start,
    end: start + fragment.length,
    level,
    suggestion,
  }));
}

/** Where the fragment stands as a word of its own, or else its first place. A single sign: its last place. */
function findFragment(text: string, fragment: string): number[] {
  const starts = findAll(text, fragment);
  if (FINAL_SIGN.test(fragment)) return starts.slice(-1);
  const wholeWords = starts.filter((start) => isWholeWord(text, start, start + fragment.length));
  return wholeWords.length > 0 ? wholeWords : starts.slice(0, 1);
}

function findAll(text: string, fragment: string): number[] {
  const starts: number[] = [];
  if (!fragment) return starts;
  let start = text.indexOf(fragment);
  while (start >= 0) {
    starts.push(start);
    start = text.indexOf(fragment, start + fragment.length);
  }
  return starts;
}

/** False if a letter or a digit continues the piece on either side. */
function isWholeWord(text: string, start: number, end: number): boolean {
  return !isInsideWord(text, start) && !isInsideWord(text, end);
}

function isInsideWord(text: string, position: number): boolean {
  return LETTER_OR_DIGIT.test(text.charAt(position - 1)) && LETTER_OR_DIGIT.test(text.charAt(position));
}

/** Marks that overlap become one. */
function cut(text: string, marks: readonly Mark[]): Piece[] {
  const sorted = [...marks].sort((first, second) => first.start - second.start);
  const pieces: Piece[] = [];
  let position = 0;
  for (const { kind, start, end, level, suggestion } of mergeOverlapping(sorted)) {
    if (start > position) pieces.push({ kind: "plain", text: text.slice(position, start) });
    const piece = text.slice(start, end);
    pieces.push(kind === "space" ? { kind, text: piece, level } : { kind, text: piece, level, suggestion });
    position = end;
  }
  if (position < text.length) pieces.push({ kind: "plain", text: text.slice(position) });
  return pieces;
}

function mergeOverlapping(marks: readonly Mark[]): Mark[] {
  const merged: Mark[] = [];
  for (const mark of marks) {
    const last = merged.at(-1);
    if (last && mark.start < last.end) merged[merged.length - 1] = merge(last, mark);
    else merged.push(mark);
  }
  return merged;
}

/** A suggestion for a part of the merged piece would not fit the whole. */
function merge(first: Mark, second: Mark): Mark {
  const isSamePlace = first.start === second.start && first.end === second.end;
  return {
    kind: "mark",
    start: first.start,
    end: Math.max(first.end, second.end),
    level: LEVELS.indexOf(first.level) <= LEVELS.indexOf(second.level) ? first.level : second.level,
    suggestion: isSamePlace ? first.suggestion || second.suggestion : "",
  };
}
