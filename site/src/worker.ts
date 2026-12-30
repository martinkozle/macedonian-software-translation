/** Runs the checker of the skill, unchanged, in Python compiled for the browser. */

import { loadPyodide, type PyodideAPI } from "pyodide";
import type { PyProxy } from "pyodide/ffi";
import type { SourceFile } from "./files.ts";
import type { CheckAnswer, CheckRequest } from "./worker-messages.ts";

/** The function of bridge.py. */
type ReviewAsJson = (paths: PyProxy) => string;

const SCRIPTS = "/skill/scripts";

const python = startPython();
python.then(
  () => self.postMessage("ready"),
  (error: unknown) => self.postMessage(`failed: ${error}`),
);
// Pyodide waits for ever if its WebAssembly file does not arrive, and only this event tells of it.
self.addEventListener("unhandledrejection", (event) => self.postMessage(`failed: ${event.reason}`));

self.addEventListener("message", async (event: MessageEvent<CheckRequest>) => {
  const [port] = event.ports;
  port?.postMessage(await answer(event.data.files));
});

async function startPython(): Promise<PyodideAPI> {
  const [api, sources] = await Promise.all([
    loadPyodide({ indexURL: new URL("pyodide/", import.meta.url).href }),
    loadSources(),
  ]);
  for (const [path, content] of Object.entries(sources)) writeFile(api, `/skill/${path}`, content);
  api.runPython(`import sys; sys.path.insert(0, "${SCRIPTS}")\nfrom bridge import review_as_json`);
  return api;
}

/** The Python files and the glossary table of the skill, by their path in it. */
async function loadSources(): Promise<Record<string, string>> {
  const response = await fetch(new URL("skill.json", import.meta.url));
  if (!response.ok) throw new Error(`skill.json: ${response.status}`);
  return response.json();
}

async function answer(files: readonly SourceFile[]): Promise<CheckAnswer> {
  try {
    const api = await python;
    const paths = files.map((file, index) => {
      const path = `/files/${index}/${file.name}`; // both files can have the name strings.xml
      writeFile(api, path, file.bytes);
      return path;
    });
    const reviewAsJson: ReviewAsJson = api.globals.get("review_as_json");
    return { review: reviewAsJson(api.toPy(paths)) };
  } catch (error) {
    return { failure: String(error) };
  }
}

function writeFile(api: PyodideAPI, path: string, content: string | Uint8Array): void {
  api.FS.mkdirTree(path.slice(0, path.lastIndexOf("/")));
  api.FS.writeFile(path, content);
}
