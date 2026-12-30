/** What happens with the files that the visitor chose. The panel and the notice show it. */

import { ACCEPTED_FORMATS, type HalfOfPair, type SourceFile } from "./files.ts";
import { fill, type Language, TEXTS } from "./text.ts";

export type Choice =
  | { readonly kind: "empty"; readonly isLoaded: boolean }
  | ({ readonly kind: "needs-other" } & HalfOfPair)
  /** The checker is still loading. */
  | { readonly kind: "waiting"; readonly files: readonly SourceFile[] }
  | { readonly kind: "checking"; readonly files: readonly SourceFile[] }
  | { readonly kind: "refused"; readonly files: readonly SourceFile[]; readonly refusal: Refusal };

/** Why there is no result. */
export interface Refusal {
  readonly title: string;
  readonly detail: string;
  /** Where the reading of the file stopped; null if that is not known. */
  readonly brokenLine: number | null;
  /** What helps: other files, or loading the page again. */
  readonly remedy: "choose-file" | "reload";
}

/** What a choice says: the heading, and a sentence if one is needed. */
interface Description {
  readonly heading: string;
  readonly detail: string;
}

export function describeChoice(language: Language, choice: Choice): Description {
  const { panel } = TEXTS[language];
  switch (choice.kind) {
    case "empty":
      return { heading: "", detail: "" };
    case "needs-other":
      return {
        heading: choice.isMacedonian ? panel.needsEnglish : panel.needsMacedonian,
        detail: choice.areBothMacedonian ? panel.bothMacedonian : "",
      };
    case "waiting":
    case "checking":
      return { heading: panel[choice.kind], detail: "" };
    case "refused":
      return { heading: choice.refusal.title, detail: choice.refusal.detail };
  }
}

export function acceptedFormats(language: Language): string {
  return fill(TEXTS[language].refusal.accepted, { formats: ACCEPTED_FORMATS.flat().join(", ") });
}
