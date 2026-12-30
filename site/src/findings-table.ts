/** The findings as a table for a spreadsheet, for people who correct a translation without an agent. */

import type { LocatedFinding } from "./review.ts";
import { inLanguage, type Language, TEXTS } from "./text.ts";

/** Excel expects the separator of the region; in Macedonia a comma stands in decimal numbers. */
const SEPARATORS: Readonly<Record<Language, string>> = { mk: ";", en: "," };

/** Without this sign Excel does not read the letters as UTF-8. */
const BYTE_ORDER_MARK = "\uFEFF";

export function downloadFindings(
  language: Language,
  files: string,
  findings: readonly LocatedFinding[],
): void {
  const url = URL.createObjectURL(new Blob([findingsTable(language, findings)], { type: "text/csv" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${files}.csv`;
  link.click();
  URL.revokeObjectURL(url);
}

function findingsTable(language: Language, findings: readonly LocatedFinding[]): string {
  const { table, result } = TEXTS[language];
  const heading = [table.kind, table.key, table.english, table.macedonian, table.message, table.suggestion];
  const rows = findings.map(({ key, finding, pair }) => [
    result[`${finding.level}_one`],
    key,
    pair?.english ?? "",
    pair?.macedonian ?? "",
    inLanguage(language, finding.message),
    finding.suggestion,
  ]);
  const lines = [heading, ...rows].map((cells) => cells.map(toCell).join(SEPARATORS[language]));
  return `${BYTE_ORDER_MARK}${lines.join("\r\n")}\r\n`;
}

/** A text such as "- choose -" would be a formula, if there were no apostrophe before it. */
function toCell(text: string): string {
  const safe = /^[=+\-@\t]/.test(text) ? `'${text}` : text;
  return `"${safe.replaceAll('"', '""')}"`;
}
