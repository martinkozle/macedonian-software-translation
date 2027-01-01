/** The ways to install the skill: links that open an app on this computer, and commands for any computer. */

import { NAME, REPOSITORY, REPOSITORY_PATH } from "../src/links.ts";
import { INSTALL_NPX } from "../src/prompts.ts";
import { type Language, TEXTS } from "../src/text.ts";

interface AppLink {
  readonly app: string;
  readonly link: string;
}

export interface InstallCommand {
  readonly agent: string;
  readonly command: string;
}

const INSTALL_CLAUDE = `/plugin install ${NAME} --marketplace ${REPOSITORY_PATH}`;

/** vscode.dev passes it to VS Code. */
const VSCODE_LINK = `vscode://chat-plugin/install?source=${encodeURIComponent(REPOSITORY_PATH)}&plugin=${NAME}`;

export const APP_LINKS: readonly AppLink[] = [
  { app: "VS Code", link: `https://vscode.dev/redirect?url=${encodeURIComponent(VSCODE_LINK)}` },
  { app: "Claude Code", link: `claude-cli://open?q=${encodeURIComponent(INSTALL_CLAUDE)}` },
  { app: "Codex", link: `codex://new?prompt=${encodeURIComponent(installPrompt("codex"))}` },
  {
    app: "Cursor",
    link: `https://cursor.com/link/prompt?text=${encodeURIComponent(installPrompt("cursor"))}`,
  },
];

/** They work on a server too, where no link can open an app. */
export function installCommands(language: Language): readonly InstallCommand[] {
  return [
    { agent: "Claude Code", command: INSTALL_CLAUDE },
    { agent: "Antigravity", command: `agy plugin install ${REPOSITORY}` },
    { agent: TEXTS[language].agent.others, command: INSTALL_NPX },
  ];
}

/** Only installs; the visitor says later what to translate. */
function installPrompt(agent: "codex" | "cursor"): string {
  return `Install the skill ${NAME}. Run: ${INSTALL_NPX} --global --agent ${agent}`;
}
