/** Safe HTML: a template string in which every value is escaped, unless it is HTML already. */

export class Html {
  readonly source: string;

  constructor(source: string) {
    this.source = source;
  }
}

type Part = string | number | Html | readonly Html[];

export function html(strings: TemplateStringsArray, ...parts: Part[]): Html {
  const [first = "", ...rest] = strings.raw;
  return new Html(first + rest.map((string, index) => toSource(parts[index] ?? "") + string).join(""));
}

export const NOTHING = new Html("");

function toSource(part: Part): string {
  if (part instanceof Html) return part.source;
  if (typeof part === "object") return part.map((item) => item.source).join("");
  return escapeText(String(part));
}

function escapeText(text: string): string {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
