/** Serves dist/ as GitHub Pages does: below the name of the repository, and compressed. */

import { readFile, stat } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join, normalize } from "node:path";
import { gzipSync } from "node:zlib";

const DIST = join(import.meta.dirname, "../dist");
const PORT = 4173;
const BASE = "/macedonian-software-translation/";
const TYPES: Readonly<Record<string, string>> = {
  ".css": "text/css",
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".json": "application/json",
  ".mjs": "text/javascript",
  ".svg": "image/svg+xml",
  ".wasm": "application/wasm",
};

/** By path and time of the last change, so that a new build is served without a restart. */
const compressed = new Map<string, Buffer>();

async function load(path: string): Promise<Buffer> {
  const version = `${path} ${(await stat(path)).mtimeMs}`;
  const known = compressed.get(version);
  if (known) return known;
  const content = gzipSync(await readFile(path));
  compressed.set(version, content);
  return content;
}

const server = createServer(async (request, response) => {
  const { pathname } = new URL(request.url ?? "/", "http://localhost");
  const path = normalize(join(DIST, pathname.slice(BASE.length), pathname.endsWith("/") ? "index.html" : ""));
  try {
    if (!pathname.startsWith(BASE) || !path.startsWith(DIST)) throw new Error("outside the site");
    const content = await load(path);
    const type = TYPES[extname(path)] ?? "application/octet-stream";
    response.writeHead(200, { "content-type": type, "content-encoding": "gzip" }).end(content);
  } catch {
    response.writeHead(404).end();
  }
});

server.listen(PORT, () => console.log(`http://localhost:${PORT}${BASE}`));
