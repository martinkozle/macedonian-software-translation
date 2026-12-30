import type { Language } from "./text.ts";

export const REPOSITORY = "https://github.com/martinkozle/macedonian-software-translation";
export const GLOSSARY = `${REPOSITORY}/blob/main/dist/GLOSSARY.md`;
export const NEW_ISSUE = `${REPOSITORY}/issues/new`;

export const HANDBOOK: Readonly<Record<Language, string>> = {
  mk: `${REPOSITORY}/blob/main/GUIDE.mk.md`,
  en: `${REPOSITORY}/blob/main/GUIDE.md`,
};
