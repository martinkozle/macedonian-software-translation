import type { Language } from "./text.ts";

/** Of the skill, the plugin and the repository. */
export const NAME = "macedonian-software-translation";
export const REPOSITORY_PATH = `martinkozle/${NAME}`;
export const REPOSITORY = `https://github.com/${REPOSITORY_PATH}`;
export const GLOSSARY = `${REPOSITORY}/blob/main/dist/GLOSSARY.md`;
export const NEW_ISSUE = `${REPOSITORY}/issues/new`;

export const HANDBOOK: Readonly<Record<Language, string>> = {
  mk: `${REPOSITORY}/blob/main/GUIDE.mk.md`,
  en: `${REPOSITORY}/blob/main/GUIDE.md`,
};
