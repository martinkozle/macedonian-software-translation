/** Groups the findings by rule, so that a mistake that repeats 50 times is read once. */

import { type Finding, LEVELS, type Level, type LocatedFinding, type Message } from "./review.ts";

export interface RuleGroup {
  /** The same for the same rule in another selection of findings. */
  readonly id: string;
  /** Null for the texts that a search found. */
  readonly level: Level | null;
  /** Null if the findings are from different rules. */
  readonly title: Message | null;
  readonly findings: readonly LocatedFinding[];
}

interface Correction {
  readonly wrong: string;
  readonly right: string;
  readonly count: number;
}

/** More different corrections than this do not fit in a heading; each text shows its own. */
const CORRECTIONS_IN_HEADING = 3;

/** By level, the most frequent rule first. Rules with a single finding come together at the end of a level. */
export function groupByRule(findings: readonly LocatedFinding[]): RuleGroup[] {
  return LEVELS.flatMap((level) => {
    const groups = groupLevel(
      level,
      findings.filter(({ finding }) => finding.level === level),
    );
    const single = groups.filter((group) => group.findings.length === 1);
    if (single.length < 2) return groups;
    const collected: RuleGroup = {
      id: `${level} single`,
      level,
      title: null,
      findings: single.flatMap((group) => group.findings),
    };
    return [...groups.filter((group) => group.findings.length > 1), collected];
  });
}

function groupLevel(level: Level, findings: readonly LocatedFinding[]): RuleGroup[] {
  const byTitle = Map.groupBy(findings, ({ finding }) => finding.rule.english);
  return [...byTitle.entries()]
    .map(([title, found]) => ({
      id: `${level} ${title}`,
      level,
      title: found[0]?.finding.rule ?? null,
      findings: found,
    }))
    .sort((first, second) => second.findings.length - first.findings.length);
}

/** The corrections that hold for the whole group; empty if they are too many or if one is not known. */
export function commonCorrections(group: RuleGroup): Correction[] {
  const findings = group.findings.map(({ finding }) => finding);
  if (findings.some((finding) => !finding.suggestion)) return [];
  const byWord = Map.groupBy(findings, (finding) =>
    `${finding.fragment} ${finding.suggestion}`.toLowerCase(),
  );
  if (byWord.size > CORRECTIONS_IN_HEADING) return [];
  return [...byWord.values()].flatMap(([first, ...more]) =>
    first ? [{ wrong: first.fragment, right: first.suggestion, count: more.length + 1 }] : [],
  );
}

/** What the message says beyond the wrong word and the title of its rule; empty if nothing. */
export function messageDetail(finding: Finding, language: keyof Message): string {
  const detail = finding.message[language].replace(/^„[^“]*“: /, "");
  return detail.toLowerCase() === finding.rule[language].toLowerCase() ? "" : detail;
}

/** The findings of one text belong together, in the order in which the texts come first. */
export function groupByText(findings: readonly LocatedFinding[]): LocatedFinding[][] {
  const byText = Map.groupBy(findings, ({ key, pair }) =>
    JSON.stringify([key, pair?.english, pair?.macedonian]),
  );
  return [...byText.values()];
}
