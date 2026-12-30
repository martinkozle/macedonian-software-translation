/** Decides which of the files that the visitor chose can be checked, and in which order. */

import type { Language } from "./text.ts";

export interface SourceFile {
  readonly name: string;
  readonly bytes: Uint8Array<ArrayBuffer>;
}

/** The file waits for the one in the other language. */
export interface HalfOfPair {
  readonly file: SourceFile;
  readonly isMacedonian: boolean;
  /** Both files that were chosen are Macedonian, and one of them is kept. */
  readonly areBothMacedonian: boolean;
}

type Selection =
  /** Ready for the checker: one file, or the English one and then the Macedonian one. */
  | { readonly kind: "complete"; readonly files: readonly SourceFile[] }
  | ({ readonly kind: "needs-other" } & HalfOfPair)
  | { readonly kind: "unknown-type"; readonly file: SourceFile }
  /** Several files, although one of this type has both languages. */
  | { readonly kind: "too-many"; readonly type: string }
  /** More than two files, or two of different types. */
  | { readonly kind: "no-pair" }
  | { readonly kind: "no-macedonian" };

/** Files that hold both languages. */
const SINGLE_FILE_TYPES = [".po", ".xlf", ".xliff", ".tsv"];

/** Files that hold one language each. The two files of a translation are from the same group. */
const PAIRED_FILE_TYPES = [[".json", ".arb"], [".xml"], [".md", ".markdown", ".txt"]];

export const ACCEPTED_TYPES = [...SINGLE_FILE_TYPES, ...PAIRED_FILE_TYPES.flat()];

/** For the visitor: the types of a single file, and those of two. Not every .xml file is a translation. */
export const ACCEPTED_FORMATS = [SINGLE_FILE_TYPES, [".json", ".arb", "strings.xml", ".md", ".txt"]] as const;

/** From this part of Cyrillic letters a file counts as Macedonian: its keys and tags are in Latin letters. */
const MACEDONIAN_SHARE = 0.1;

/** `earlier` is a file that already waits for the other language. */
export function selectFiles(chosen: readonly SourceFile[], earlier: SourceFile | null): Selection {
  const unknown = chosen.find((file) => !isKnownType(file));
  if (unknown) return { kind: "unknown-type", file: unknown };
  const single = chosen.find((file) => SINGLE_FILE_TYPES.includes(fileType(file)));
  if (single) {
    return chosen.length === 1
      ? { kind: "complete", files: chosen }
      : { kind: "too-many", type: fileType(single) };
  }
  const [first, second, ...more] = chosen;
  if (!first || more.length > 0) return { kind: "no-pair" };
  if (second) return canBePair(first, second) ? orderPair(first, second) : { kind: "no-pair" };
  if (earlier && canBePair(earlier, first)) return orderPair(earlier, first);
  return {
    kind: "needs-other",
    file: first,
    isMacedonian: languageOfFile(first) === "mk",
    areBothMacedonian: false,
  };
}

/** English is only the answer that is left: a file in any Latin letters counts as English. */
function languageOfFile(file: SourceFile): Language {
  return cyrillicShare(file) >= MACEDONIAN_SHARE ? "mk" : "en";
}

export function isKnownType(file: SourceFile): boolean {
  return ACCEPTED_TYPES.includes(fileType(file));
}

function fileType(file: SourceFile): string {
  return splitName(file.name).extension.toLowerCase();
}

/** The extension has its dot; it is empty if there is none. */
export function splitName(name: string): { stem: string; extension: string } {
  const extension = /\.[^.]*$/.exec(name)?.[0] ?? "";
  return { stem: name.slice(0, name.length - extension.length), extension };
}

function canBePair(first: SourceFile, second: SourceFile): boolean {
  return PAIRED_FILE_TYPES.some(
    (group) => group.includes(fileType(first)) && group.includes(fileType(second)),
  );
}

function orderPair(first: SourceFile, second: SourceFile): Selection {
  if (languageOfFile(first) === "mk" && languageOfFile(second) === "mk") {
    return { kind: "needs-other", file: first, isMacedonian: true, areBothMacedonian: true };
  }
  const [firstShare, secondShare] = [cyrillicShare(first), cyrillicShare(second)];
  if (firstShare === 0 && secondShare === 0) return { kind: "no-macedonian" };
  return { kind: "complete", files: firstShare <= secondShare ? [first, second] : [second, first] };
}

/** The part of the letters that is Cyrillic, from 0 to 1. */
function cyrillicShare(file: SourceFile): number {
  const text = new TextDecoder().decode(file.bytes);
  const letters = text.match(/\p{L}/gu)?.length ?? 0;
  const cyrillic = text.match(/\p{Script=Cyrillic}/gu)?.length ?? 0;
  return letters === 0 ? 0 : cyrillic / letters;
}
