/** Writes the site to dist/: the scripts, the fonts, Python, the files of the skill and both pages. */

import { execFileSync } from "node:child_process";
import { cpSync, globSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { build } from "esbuild";
import { parseReview, type Review } from "../src/review.ts";
import { renderPage } from "./page.ts";

const SITE = join(import.meta.dirname, "..");
const DIST = join(SITE, "dist");
const ASSETS = join(DIST, "assets");
const SKILL = join(SITE, "../skills/macedonian-software-translation");
const PYODIDE_FILES = ["pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"];

async function bundle(): Promise<void> {
  await build({
    entryPoints: ["main.ts", "worker.ts", "style.css"].map((name) => join(SITE, "src", name)),
    outdir: ASSETS,
    assetNames: "fonts/[name]",
    loader: { ".woff2": "file" },
    external: ["node:*"], // Pyodide imports these only in Node
    bundle: true,
    minify: true,
    format: "esm",
    target: "es2022",
    logLevel: "warning",
  });
}

function copyPyodide(): void {
  for (const name of PYODIDE_FILES) {
    cpSync(join(SITE, "node_modules/pyodide", name), join(ASSETS, "pyodide", name));
  }
}

/** The licence of the fonts asks that its text goes with them. */
function copyFontLicences(): void {
  for (const font of ["source-sans-3", "source-serif-4"]) {
    cpSync(
      join(SITE, "node_modules/@fontsource-variable", font, "LICENSE"),
      join(ASSETS, "fonts", `${font}-licence.txt`),
    );
  }
}

/** The Python files and the glossary table in one file, so that the browser needs no list of them. */
function packSkill(): void {
  const paths = [...globSync("scripts/mktext/*.py", { cwd: SKILL }), "references/terms.tsv"];
  const files = paths.map((path) => [path, readFileSync(join(SKILL, path), "utf8")]);
  const bridge = ["scripts/bridge.py", readFileSync(join(SITE, "bridge.py"), "utf8")];
  write("assets/skill.json", JSON.stringify(Object.fromEntries([...files, bridge])));
}

function reviewExample(): Review {
  const files = ["en.json", "mk.json"].map((name) => join(SITE, "example", name));
  const json = execFileSync("python3", ["-B", join(SITE, "bridge.py"), ...files], {
    encoding: "utf8",
    env: { ...process.env, PYTHONPATH: join(SKILL, "scripts") },
  });
  const review = parseReview(json);
  if ("problem" in review) throw new Error(review.problem.english);
  write("assets/example.json", json);
  return review;
}

function write(path: string, content: string): void {
  const target = join(DIST, path);
  mkdirSync(dirname(target), { recursive: true });
  writeFileSync(target, content);
}

rmSync(DIST, { recursive: true, force: true });
await bundle();
copyPyodide();
copyFontLicences();
packSkill();
const example = reviewExample();
cpSync(join(SITE, "example"), join(DIST, "example"), { recursive: true });
cpSync(join(SITE, "public"), DIST, { recursive: true });
write("index.html", renderPage("mk", example).source);
write("en/index.html", renderPage("en", example).source);
