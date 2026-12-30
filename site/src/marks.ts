/** Finds the places in a Macedonian text that the findings are about. */

import { type Finding, LEVELS, type Level } from "./review.ts";

/** A piece of the text. Without notes it is not marked. */
export interface Piece {
  readonly text: string;
  readonly level: Level | null;
  /** The numbers of the notes about this piece, from 1. */
  readonly notes: readonly number[];
}

interface Mark {
  readonly start: number;
  readonly end: number;
  readonly level: Level;
  readonly note: number;
}

const FINAL_SIGN = /^[.?!:…]$/;
const LETTER_OR_DIGIT = /[\p{L}\p{N}_]/u;

/** Cuts the text into marked and unmarked pieces. Marks that overlap become one. */
export function markPieces(text: string, findings: readonly Finding[]): Piece[] {
  const marks = findings
    .flatMap((finding, index) => findMarks(text, finding, index + 1))
    .sort((first, second) => first.start - second.start);
  const pieces: Piece[] = [];
  let position = 0;
  for (const group of mergeOverlapping(marks)) {
    const start = Math.min(...group.map((mark) => mark.start));
    const end = Math.max(...group.map((mark) => mark.end));
    if (start > position) pieces.push({ text: text.slice(position, start), level: null, notes: [] });
    pieces.push({
      text: text.slice(start, end),
      level: worstLevel(group),
      notes: [...new Set(group.map((mark) => mark.note))].sort((first, second) => first - second),
    });
    position = end;
  }
  if (position < text.length) pieces.push({ text: text.slice(position), level: null, notes: [] });
  return pieces;
}

function findMarks(text: string, finding: Finding, note: number): Mark[] {
  return findFragment(text, finding.fragment).map((start) => ({
    start,
    end: start + finding.fragment.length,
    level: finding.level,
    note,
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

function mergeOverlapping(marks: readonly Mark[]): Mark[][] {
  const groups: Mark[][] = [];
  for (const mark of marks) {
    const last = groups.at(-1);
    if (last?.some((other) => mark.start < other.end)) last.push(mark);
    else groups.push([mark]);
  }
  return groups;
}

function worstLevel(marks: readonly Mark[]): Level | null {
  return LEVELS.find((level) => marks.some((mark) => mark.level === level)) ?? null;
}
