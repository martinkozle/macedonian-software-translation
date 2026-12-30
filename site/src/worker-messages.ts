/** What the page and the worker send each other about one check. */

import type { SourceFile } from "./files.ts";

export interface CheckRequest {
  readonly files: readonly SourceFile[];
}

export type CheckAnswer = { readonly review: string } | { readonly failure: string };
