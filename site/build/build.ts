/** Writes the site to dist/: the scripts, the fonts, Python, the files of the skill and both pages. */

import { cpSync, globSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { build } from "esbuild";
import { readExample } from "./example.ts";
import { readGlossary } from "./glossary.ts";
import { readMistakes } from "./handbook.ts";
import { type PageContent, renderPage } from "./page.ts";
import { DIST, SITE, SKILL } from "./paths.ts";

const ASSETS = join(DIST, "assets");
const PYODIDE_FILES = ["pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"];
const FONTS = [
  "@fontsource-variable/commissioner",
  "@fontsource-variable/wix-madefor-text",
  "@fontsource/ibm-plex-mono",
];

async function bundle(): Promise<void> {
  await build({
    entryPoints: ["main.ts", "worker.ts", "styles/style.css"].map((name) => join(SITE, "src", name)),
    outdir: ASSETS,
    entryNames: "[name]",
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
  for (const font of FONTS) {
    cpSync(
      join(SITE, "node_modules", font, "LICENSE"),
      join(ASSETS, "fonts", `${basename(font)}-licence.txt`),
    );
  }
}

/** The Python files and the tables that they read in one file, so that the browser needs no list of them. */
function packSkill(): void {
  const paths = ["scripts/mktext/*.py", "references/*.tsv"].flatMap((pattern) =>
    globSync(pattern, { cwd: SKILL }),
  );
  const files = paths.map((path) => [path, readFileSync(join(SKILL, path), "utf8")]);
  const bridge = ["scripts/bridge.py", readFileSync(join(SITE, "bridge.py"), "utf8")];
  write("assets/skill.json", JSON.stringify(Object.fromEntries([...files, bridge])));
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
cpSync(join(SITE, "public"), DIST, { recursive: true });
const content: PageContent = {
  example: readExample(),
  glossary: readGlossary(),
  mistakes: readMistakes(),
};
write("assets/glossary.json", JSON.stringify(content.glossary.terms));
write("assets/example.json", JSON.stringify(content.example.review));
write("index.html", renderPage("mk", content).source);
write("en/index.html", renderPage("en", content).source);
