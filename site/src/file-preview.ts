/** The few lines of a chosen file that the panel draws, so that the visitor recognizes it. */

import { type SourceFile, splitName } from "./files.ts";

export interface Preview {
  readonly lines: readonly string[];
  /** Which of the lines cannot be read; null if none is known. */
  readonly brokenIndex: number | null;
}

/** More does not fit in the drawing. */
const LINES = 18;
const LETTERS = 80;
/** Enough for the first lines; a file can have megabytes. */
const START_BYTES = 8000;
const LINES_BEFORE_BROKEN = 2;

/** `brokenLine` counts from 1, as the messages of the checker do. */
export function previewFile(file: SourceFile, brokenLine: number | null): Preview {
  const bytes = brokenLine ? file.bytes : file.bytes.subarray(0, START_BYTES);
  const start = brokenLine ? Math.max(brokenLine - 1 - LINES_BEFORE_BROKEN, 0) : 0;
  const lines = new TextDecoder()
    .decode(bytes)
    .split("\n", start + LINES)
    .slice(start);
  return {
    lines: lines.map((line) => line.slice(0, LETTERS)),
    brokenIndex: brokenLine ? brokenLine - 1 - start : null,
  };
}

/** The file that the checker could not read; null if it can be either of two. */
export function findBrokenFile(files: readonly SourceFile[]): SourceFile | null {
  const [first, second] = files;
  if (first && !second) return first;
  return files.find((file) => isJson(file) && !canBeParsed(file)) ?? null;
}

/** From a message such as "line 3 is not correct"; null if it names no line. */
export function findBrokenLine(message: string): number | null {
  const number = /\bline (\d+)/.exec(message)?.[1];
  return number ? Number(number) : null;
}

function isJson(file: SourceFile): boolean {
  return [".json", ".arb"].includes(splitName(file.name).extension.toLowerCase());
}

function canBeParsed(file: SourceFile): boolean {
  try {
    JSON.parse(new TextDecoder().decode(file.bytes));
    return true;
  } catch {
    return false;
  }
}
