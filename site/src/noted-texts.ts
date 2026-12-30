/** Groups and selects the findings, so that each text is shown once with all its notes. */

import { type Finding, LEVELS, type Level, type LocatedFinding, type TextPair } from "./review.ts";

/** A text and what the checker found in it. */
export interface NotedText {
  readonly key: string;
  /** Null for findings about the whole file. */
  readonly pair: TextPair | null;
  readonly findings: readonly Finding[];
}

/** What the visitor wants to see; null means everything. */
export interface Filter {
  readonly level: Level | null;
  /** The English of a message. */
  readonly message: string | null;
}

export interface MessageCount {
  readonly finding: Finding;
  readonly count: number;
}

export const NO_FILTER: Filter = { level: null, message: null };

/** One entry per text, those with errors first, otherwise in the order of the file. */
export function groupByText(findings: readonly LocatedFinding[]): NotedText[] {
  const groups: { key: string; pair: TextPair | null; findings: Finding[] }[] = [];
  for (const located of findings) {
    const last = groups.at(-1);
    if (last && last.key === located.key && isSamePair(last.pair, located.pair)) {
      last.findings.push(located.finding);
    } else {
      groups.push({ key: located.key, pair: located.pair, findings: [located.finding] });
    }
  }
  return groups.sort((first, second) => worstLevel(first) - worstLevel(second));
}

function isSamePair(first: TextPair | null, second: TextPair | null): boolean {
  return first?.english === second?.english && first?.macedonian === second?.macedonian;
}

function worstLevel(text: NotedText): number {
  return Math.min(...text.findings.map((finding) => LEVELS.indexOf(finding.level)));
}

/** The texts with only the findings that the filter lets through. */
export function applyFilter(texts: readonly NotedText[], filter: Filter): NotedText[] {
  return texts
    .map((text) => ({ ...text, findings: text.findings.filter((finding) => passes(finding, filter)) }))
    .filter((text) => text.findings.length > 0);
}

function passes(finding: Finding, filter: Filter): boolean {
  return (
    (filter.level === null || finding.level === filter.level) &&
    (filter.message === null || finding.message.english === filter.message)
  );
}

/** Each different message with the number of times it occurs, the most frequent first. */
export function countMessages(texts: readonly NotedText[]): MessageCount[] {
  const counts = new Map<string, { finding: Finding; count: number }>();
  for (const finding of texts.flatMap((text) => text.findings)) {
    const entry = counts.get(finding.message.english);
    if (entry) entry.count += 1;
    else counts.set(finding.message.english, { finding, count: 1 });
  }
  return [...counts.values()].sort((first, second) => second.count - first.count);
}

/** As `check.py` counts: every error and warning, but each word only once. */
export function countLevel(texts: readonly NotedText[], level: Level): number {
  const findings = texts.flatMap((text) => text.findings).filter((finding) => finding.level === level);
  return level === "term"
    ? new Set(findings.map((finding) => finding.message.english)).size
    : findings.length;
}
