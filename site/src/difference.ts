/** Finds the letters that make a wrong word wrong. */

/** The same start and end, and what differs between them. */
export interface Difference {
  readonly start: string;
  readonly wrong: string;
  readonly right: string;
  readonly end: string;
}

/** Null if the two are different words, so that single letters say nothing. */
export function findDifference(wrong: string, right: string): Difference | null {
  const shorter = Math.min(wrong.length, right.length);
  let start = 0;
  while (start < shorter && wrong[start] === right[start]) start += 1;
  let end = 0;
  while (end < shorter - start && wrong.at(-1 - end) === right.at(-1 - end)) end += 1;
  if ((start + end) * 2 < Math.min(wrong.length, right.length)) return null;
  return {
    start: wrong.slice(0, start),
    wrong: wrong.slice(start, wrong.length - end),
    right: right.slice(start, right.length - end),
    end: wrong.slice(wrong.length - end),
  };
}
