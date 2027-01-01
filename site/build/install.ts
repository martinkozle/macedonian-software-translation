/** The ways to install the skill: a link that opens an app, or a command to copy for an app without such a link. */

import { NAME, REPOSITORY, REPOSITORY_PATH } from "../src/links.ts";
import { INSTALL_NPX } from "../src/prompts.ts";

type InstallWay =
  { readonly app: string; readonly link: string } | { readonly app: string; readonly command: string };

const INSTALL_CLAUDE = `/plugin install ${NAME} --marketplace ${REPOSITORY_PATH}`;

/** vscode.dev passes it to VS Code. */
const VSCODE_LINK = `vscode://chat-plugin/install?source=${encodeURIComponent(REPOSITORY_PATH)}&plugin=${NAME}`;

export const INSTALL_WAYS: readonly InstallWay[] = [
  { app: "VS Code", link: `https://vscode.dev/redirect?url=${encodeURIComponent(VSCODE_LINK)}` },
  { app: "Claude Code", link: `claude-cli://open?q=${encodeURIComponent(INSTALL_CLAUDE)}` },
  { app: "Codex", link: `codex://new?prompt=${encodeURIComponent(installPrompt("codex"))}` },
  {
    app: "Cursor",
    link: `https://cursor.com/link/prompt?text=${encodeURIComponent(installPrompt("cursor"))}`,
  },
  { app: "Antigravity", command: `agy plugin install ${REPOSITORY}` },
  { app: "npx skills", command: INSTALL_NPX },
];

/** Only installs; the visitor says later what to translate. */
function installPrompt(agent: "codex" | "cursor"): string {
  return `Install the skill ${NAME}. Run: ${INSTALL_NPX} --global --agent ${agent}`;
}
