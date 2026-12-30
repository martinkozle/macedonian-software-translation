/** What the visitor copies for an agent. It is in English in both languages of the page. */

import { REPOSITORY } from "./links.ts";
import type { LocatedFinding } from "./review.ts";

export const INSTALL_CLAUDE =
  "/plugin install macedonian-software-translation --marketplace martinkozle/macedonian-software-translation";

export const INSTALL_NPX = "npx skills add martinkozle/macedonian-software-translation";

export const SKILL_PROMPT = `Install the skill macedonian-software-translation from ${REPOSITORY}
${INSTALL_NPX}

Then use it in this project. Translate the texts from English into Macedonian, or review the translation if there is one already. Follow the steps in SKILL.md and run check.py until no error is left. At the end, list the texts whose meaning you had to guess.`;

/** The findings with the instructions to correct them. The messages are the same as those of `check.py`. */
export function findingsPrompt(files: string, findings: readonly LocatedFinding[]): string {
  const byMessage = Map.groupBy(
    findings,
    ({ finding }) =>
      `${finding.level}: ${finding.message.english}${finding.suggestion ? `; write „${finding.suggestion}“` : ""}`,
  );
  const groups = [...byMessage].map(
    ([message, found]) => `${message}\n${found.map(describeText).join("\n")}`,
  );
  return `A script checked this Macedonian software translation: ${files}
Correct the translation. Below is each finding with its texts: the key, then the present Macedonian text.

- error: it breaks the message or is a spelling mistake. Correct every one.
- warning: often a mistake, but not always. Read the text and decide.
- term: the glossary has another word. If the project always uses this one, keep it.

${HOW_TO_CHANGE}
When you are done, run the skill's check.py on the files again.

${groups.join("\n\n")}
`;
}

/** For a translation in which the script found nothing. */
export function reviewPrompt(files: string): string {
  return `A script checked this Macedonian software translation and found nothing: ${files}
It checks spelling, placeholders, punctuation and terms, not the meaning. Read every text next to its English source and correct what is wrong, unclear or unnatural.

${HOW_TO_CHANGE}
At the end, run the skill's check.py again and list the texts whose meaning you had to guess.`;
}

const HOW_TO_CHANGE = `Change only the Macedonian texts, not the keys, placeholders or tags. The rules, the glossary and the script are in the skill "macedonian-software-translation" (${REPOSITORY}). If you do not have it: ${INSTALL_NPX}`;

/** The key is whole, so that a search in the file finds it. */
function describeText({ key, pair }: LocatedFinding): string {
  return pair ? `- ${onOneLine(key)}\n  ${onOneLine(pair.macedonian)}` : `- ${onOneLine(key)}`;
}

/** Line breaks as the files write them. */
function onOneLine(text: string): string {
  return text.replaceAll("\n", "\\n");
}
