import { join } from "node:path";

export const SITE = join(import.meta.dirname, "..");
export const REPOSITORY_ROOT = join(SITE, "..");
export const SKILL = join(REPOSITORY_ROOT, "skills/macedonian-software-translation");
export const DIST = join(SITE, "dist");
