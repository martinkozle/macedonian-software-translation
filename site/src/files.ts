/** Decides which of the files that the visitor chose can be checked, and in which order. */

export interface SourceFile {
  readonly name: string;
  readonly bytes: Uint8Array<ArrayBuffer>;
}

export type Selection =
  /** Ready for the checker: one file, or the English one and then the Macedonian one. */
  | { readonly kind: "complete"; readonly files: readonly SourceFile[] }
  | { readonly kind: "needs-other"; readonly file: SourceFile; readonly isMacedonian: boolean }
  | { readonly kind: "unknown-type"; readonly file: SourceFile }
  | { readonly kind: "too-many" }
  | { readonly kind: "no-macedonian" };

/** Files that hold both languages. */
export const SINGLE_FILE_TYPES = [".po", ".xlf", ".xliff", ".tsv"];

/** Files that hold one language each. The two files of a translation are from the same group. */
const PAIRED_FILE_TYPES = [[".json", ".arb"], [".xml"]];

export const ACCEPTED_TYPES = [...SINGLE_FILE_TYPES, ...PAIRED_FILE_TYPES.flat()];

/** From this part of Cyrillic letters a file counts as Macedonian: its keys and tags are in Latin letters. */
const MACEDONIAN_SHARE = 0.1;

/** `earlier` is a file that already waits for the other language. */
export function selectFiles(chosen: readonly SourceFile[], earlier: SourceFile | null): Selection {
  const unknown = chosen.find((file) => !ACCEPTED_TYPES.includes(fileType(file)));
  if (unknown) return { kind: "unknown-type", file: unknown };
  const [first, second, ...more] = chosen;
  if (!first || more.length > 0) return { kind: "too-many" };
  if (second) return canBePair(first, second) ? orderPair(first, second) : { kind: "too-many" };
  if (SINGLE_FILE_TYPES.includes(fileType(first))) return { kind: "complete", files: [first] };
  if (earlier && canBePair(earlier, first)) return orderPair(earlier, first);
  return { kind: "needs-other", file: first, isMacedonian: cyrillicShare(first) >= MACEDONIAN_SHARE };
}

function fileType(file: SourceFile): string {
  return /\.[^.]*$/.exec(file.name)?.[0].toLowerCase() ?? "";
}

function canBePair(first: SourceFile, second: SourceFile): boolean {
  return PAIRED_FILE_TYPES.some(
    (group) => group.includes(fileType(first)) && group.includes(fileType(second)),
  );
}

function orderPair(first: SourceFile, second: SourceFile): Selection {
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
