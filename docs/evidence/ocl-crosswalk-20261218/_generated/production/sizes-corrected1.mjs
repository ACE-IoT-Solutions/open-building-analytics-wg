import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { resolve, dirname, relative } from "node:path";
import { gzipSync } from "node:zlib";
import { createHash } from "node:crypto";
import { parse } from "/tmp/oba-native-profiles-sql-portal-integration-20261216/web/node_modules/acorn/dist/acorn.mjs";

const dist = resolve(process.argv[2]);
const html = readFileSync(resolve(dist, "index.html"), "utf8");
const entries = [...html.matchAll(/<script\b[^>]*\bsrc="([^"]+)"[^>]*>/g)].map(
  (match) => resolve(dist, match[1]),
);
if (!entries.length) throw new Error("No production script entry");
const assets = resolve(dist, "assets");
const workers = readdirSync(assets)
  .filter((name) => name.includes("worker") && name.endsWith(".js"))
  .map((name) => resolve(assets, name));
if (!workers.length) throw new Error("No production worker found");
function graph(roots) {
  const seen = new Set();
  const pending = [...roots];
  while (pending.length) {
    const path = pending.pop();
    if (seen.has(path)) continue;
    if (!path.startsWith(dist + "/")) throw new Error("External script dependency");
    seen.add(path);
    const ast = parse(readFileSync(path, "utf8"), {
      ecmaVersion: "latest",
      sourceType: "module",
    });
    for (const node of ast.body) {
      if (
        ["ImportDeclaration", "ExportNamedDeclaration", "ExportAllDeclaration"].includes(node.type) &&
        node.source
      ) {
        if (!node.source.value.startsWith(".")) throw new Error("Nonlocal static import");
        pending.push(resolve(dirname(path), node.source.value));
      }
    }
  }
  return [...seen].sort().map((path) => {
    const bytes = readFileSync(path);
    return {
      path: relative(dist, path),
      bytes: bytes.length,
      gzipBytes: gzipSync(bytes, { level: 9 }).length,
      sha256: createHash("sha256").update(bytes).digest("hex"),
    };
  });
}
const initial = graph(entries);
const withWorkers = graph([...entries, ...workers]);
const wasmFiles = readdirSync(assets).filter((name) => name.endsWith(".wasm"));
if (wasmFiles.length !== 1) throw new Error("Expected exactly one production WASM asset");
const wasm = readFileSync(resolve(assets, wasmFiles[0]));
const report = {
  method: "Acorn parses static import/export declarations; dynamic imports remain lazy. All worker-named production chunks are conservatively included in the second graph. gzip level9 per asset.",
  initial,
  withWorkers,
  initialGzipBytes: initial.reduce((sum, row) => sum + row.gzipBytes, 0),
  entryAndAllWorkersStaticGzipBytes: withWorkers.reduce((sum, row) => sum + row.gzipBytes, 0),
  wasmGzipBytes: gzipSync(wasm, { level: 9 }).length,
  wasmSha256: createHash("sha256").update(wasm).digest("hex"),
  scriptLimit: 300 * 1024,
  wasmLimit: 2 * 1024 * 1024,
};
writeFileSync(process.argv[3], JSON.stringify(report, null, 2) + "\n");
if (report.entryAndAllWorkersStaticGzipBytes >= report.scriptLimit || report.wasmGzipBytes >= report.wasmLimit)
  throw new Error("Production size budget exceeded");
process.stdout.write(JSON.stringify(report) + "\n");
