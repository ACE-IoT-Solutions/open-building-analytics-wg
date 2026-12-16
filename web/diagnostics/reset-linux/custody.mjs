import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
export const sha = (body) =>
  crypto.createHash("sha256").update(body).digest("hex");
export const write = (name, value) =>
  fs.writeFileSync(name, JSON.stringify(value, null, 2) + "\n");
export const git = (root, ...args) =>
  execFileSync("git", ["-C", root, ...args], { encoding: "utf8" }).trim();
export const A = "0066c1597d300051ed398dc0b129f560a5696813";
export const B = "a380df004f1420ec1c0fdc36530cd45bbc2f9814";
export const productDiff = [
  "web/browser/reset-trim-body.spec.ts",
  "web/browser/reset-trim-rows.spec.ts",
  "web/src/components/ResetTrimBody.vue",
  "web/src/components/ResetTrimResults.vue",
  "web/tests/reset-trim-body-cache.test.ts",
].sort();
export function source(root, expected) {
  assert.equal(git(root, "rev-parse", "HEAD"), expected);
  assert.equal(
    git(root, "diff", "--name-only"),
    "",
    "Tracked source changed during preparation",
  );
  return {
    commit: expected,
    tree: git(root, "rev-parse", "HEAD^{tree}"),
    lockSha256: sha(fs.readFileSync(path.join(root, "web/package-lock.json"))),
  };
}
export async function shipping(base, root, workerUrl) {
  const read = async (url) => {
    const response = await fetch(url);
    assert.equal(response.status, 200, url);
    const body = Buffer.from(await response.arrayBuffer());
    const relative = new URL(url).pathname.replace(/^\//, "") || "index.html";
    const local = fs.readFileSync(path.join(root, "web/dist", relative));
    assert.equal(sha(body), sha(local), url);
    return { url, bytes: body.length, sha256: sha(body), body };
  };
  const index = await read(base + "/index.html");
  const mainPath = index.body
    .toString()
    .match(/src="([^"]+\/index-[^"]+\.js)"/)[1];
  const main = await read(new URL(mainPath, base).href);
  const worker = await read(workerUrl);
  const wasmPaths = [
    ...worker.body
      .toString()
      .matchAll(/["'`]([^"'`]*oba_wasm_bg[^"'`]*\.wasm)["'`]/g),
  ];
  assert.equal(wasmPaths.length, 1, "Actual worker must identify one WASM URL");
  const wasm = await read(new URL(wasmPaths[0][1], workerUrl).href);
  assert.ok(
    main.body.includes(
      Buffer.from(new URL(workerUrl).pathname.split("/").at(-1)),
    ),
    "Main must reference observed worker",
  );
  return [index, main, worker, wasm].map((record) => ({
    url: record.url,
    bytes: record.bytes,
    sha256: record.sha256,
  }));
}
export function context(output) {
  execFileSync("bash", [
    "-c",
    `{
    date -u; uname -a; lscpu; nproc; node --version; rustc --version; wasm-pack --version;
    cat /proc/loadavg; cat /proc/stat; cat /proc/meminfo; df -h;
    for f in /sys/fs/cgroup/cpu.max /sys/fs/cgroup/cpu.stat /sys/fs/cgroup/cpuset.cpus.effective; do
      printf '%s\\n' "$f"; cat "$f"; done
    ps -eo pid,ppid,pcpu,pmem,comm,args --sort=-pcpu;
  } > "$1"`,
    "diagnostic-context",
    output,
  ]);
}
