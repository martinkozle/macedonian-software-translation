/** What the visitor copies for an agent. It is in English in both languages of the page. */

import { REPOSITORY } from "./links.ts";
import type { NotedText } from "./noted-texts.ts";

export const INSTALL_CLAUDE =
  "/plugin install macedonian-software-translation --marketplace martinkozle/macedonian-software-translation";

export const INSTALL_OTHERS = "npx skills add martinkozle/macedonian-software-translation";

export const SKILL_PROMPT = `Install the skill "macedonian-software-translation" and use it in this project.
Source: ${REPOSITORY}
Command: ${INSTALL_OTHERS}

If the project has no Macedonian translation, translate its texts from English into Macedonian. If it has one, review it. Follow the steps in the skill's SKILL.md: look up the terms, translate or correct, and run its check.py until no error is left. At the end, list the texts whose meaning you had to guess.`;

/** The findings with the instructions to correct them. The lines are the same as those of `check.py`. */
export function findingsPrompt(files: string, texts: readonly NotedText[]): string {
  return `A script checked this Macedonian software translation: ${files}
Correct the translation. The findings are below, one per line: kind, key or English text, message.

- error: it breaks the message or is a spelling mistake. Correct every one.
- warning: often a mistake, but not always. Read the text and decide.
- term: the glossary has another word. If the project always uses this one, keep it.

Change only the Macedonian texts, not the keys, placeholders or tags. The rules, the glossary and the script are in the skill "macedonian-software-translation" (${REPOSITORY}). If you do not have it: ${INSTALL_OTHERS}
When you are done, run the skill's check.py on the files again.

${findingLines(texts).join("\n")}
`;
}

function findingLines(texts: readonly NotedText[]): string[] {
  return texts.flatMap((text) =>
    text.findings.map((finding) => `${finding.level}: ${shortKey(text.key)}: ${finding.message.english}`),
  );
}

/** The key on one line. The key of a gettext message is its whole English text. */
function shortKey(key: string): string {
  return [...key.split(/\s+/).filter(Boolean).join(" ")].slice(0, 80).join("");
}
