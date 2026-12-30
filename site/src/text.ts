/** The texts of the page in its two languages. */

import en from "../text/en.json" with { type: "json" };
import mk from "../text/mk.json" with { type: "json" };
import type { Message } from "./review.ts";

const LANGUAGES = ["mk", "en"] as const;
export type Language = (typeof LANGUAGES)[number];
type Text = typeof en;

export const TEXTS: Readonly<Record<Language, Text>> = { mk, en };

/** The two forms of a text with a number; Macedonian uses the first also for 21, 31 and 101. */
interface PluralForms {
  readonly one: string;
  readonly other: string;
}

/** Puts the values in the places of a text such as "Checked: {files}". */
export function fill(text: string, values: Readonly<Record<string, string>>): string {
  return text.replace(/\{(\w+)\}/g, (place, name: string) => values[name] ?? place);
}

/** Chrome has no Macedonian number format and would write 3,671; the German one is the same as ours: 3.671. */
const NUMBER_FORMATS: Readonly<Record<Language, Intl.NumberFormat>> = {
  mk: new Intl.NumberFormat("de"),
  en: new Intl.NumberFormat("en"),
};

export function formatNumber(language: Language, count: number): string {
  return NUMBER_FORMATS[language].format(count);
}

/** The form for the number, with the number in the place of {count}. */
export function plural(language: Language, count: number, forms: PluralForms): string {
  const form = new Intl.PluralRules(language).select(count) === "one" ? forms.one : forms.other;
  return fill(form, { count: formatNumber(language, count) });
}

export function inLanguage(language: Language, message: Message): string {
  return language === "mk" ? message.macedonian : message.english;
}

export function sentenceCase(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1);
}
