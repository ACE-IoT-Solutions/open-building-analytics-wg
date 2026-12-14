import assert from "node:assert/strict";
import { createHash, webcrypto } from "node:crypto";
import test from "node:test";
import { loadCodeAsset } from "../src/lib/code-assets";
import type { CodeAsset, CodeAssetReference } from "../src/lib/generated/cards";
Object.defineProperty(globalThis, "crypto", {
  value: webcrypto,
  configurable: true,
});
function encode(payload: unknown) {
  const body = JSON.stringify(payload);
  const sha256 = createHash("sha256").update(body).digest("hex");
  const p = payload as CodeAsset;
  const reference: CodeAssetReference = {
    schemaVersion: 1,
    language: "cdl",
    path: `implementation-code/${sha256}.json`,
    sha256,
    bytes: Buffer.byteLength(body),
    sourcePath: p.sourcePath,
    sourceBytes: p.sourceBytes,
    lineCount: p.lineCount,
    previewLineCount: p.previewLineCount,
  };
  return { body, reference };
}
function fixture(name: string) {
  return encode({
    schemaVersion: 1,
    language: "cdl",
    syntax: "json",
    sourcePath: `${name}.jsonld`,
    source: '{"name":"Δ"}',
    previewHtml: "<pre>escaped</pre>",
    sourceBytes: Buffer.byteLength('{"name":"Δ"}'),
    lineCount: 1,
    previewLineCount: 1,
  });
}
const base = new URL("https://example.test/mounted/");
const respond =
  (body: string): typeof fetch =>
  async () =>
    new Response(body);
test("mounted transport verifies whole Unicode source and deduplicates in memory", async () => {
  const item = fixture("mounted");
  let calls = 0;
  const fetcher: typeof fetch = async (url, options) => {
    calls++;
    assert.equal(String(url), new URL(item.reference.path, base).href);
    assert.equal(options?.cache, "no-store");
    return new Response(item.body);
  };
  const [a, b] = await Promise.all([
    loadCodeAsset(item.reference, base, fetcher),
    loadCodeAsset(item.reference, base, fetcher),
  ]);
  assert.equal(a.source, '{"name":"Δ"}');
  assert.equal(a, b);
  assert.equal(calls, 1);
});
test("failed request is evicted so retry recovers", async () => {
  const item = fixture("retry");
  await assert.rejects(
    loadCodeAsset(
      item.reference,
      base,
      async () => new Response("", { status: 404 }),
    ),
    /unavailable/,
  );
  assert.equal(
    (await loadCodeAsset(item.reference, base, respond(item.body))).lineCount,
    1,
  );
});
test("length and checksum reject corrupted bytes before HTML interpretation", async () => {
  const item = fixture("digest");
  await assert.rejects(
    loadCodeAsset(item.reference, base, respond(item.body + " ")),
    /verified/,
  );
  await assert.rejects(
    loadCodeAsset(
      item.reference,
      base,
      respond(item.body.replace("escaped", "altered")),
    ),
    /verified/,
  );
});
test("authenticated malformed payloads and count mismatches fail closed", async () => {
  for (const change of [
    { syntax: "modelica" },
    { sourceBytes: 50 },
    { lineCount: 20 },
    { previewLineCount: 201 },
    { source: 12 },
    { sourcePath: 12 },
  ]) {
    const item = fixture(`shape-${JSON.stringify(change)}`);
    const broken = encode({ ...JSON.parse(item.body), ...change });
    await assert.rejects(
      loadCodeAsset(broken.reference, base, respond(broken.body)),
    );
  }
  const item = fixture("syntax");
  const body = "{broken";
  const sha256 = createHash("sha256").update(body).digest("hex");
  await assert.rejects(
    loadCodeAsset(
      {
        ...item.reference,
        sha256,
        path: `implementation-code/${sha256}.json`,
        bytes: body.length,
      },
      base,
      respond(body),
    ),
  );
});
test("references cannot escape mount or borrow cached source with different metadata", async () => {
  const item = fixture("reference");
  for (const path of [
    "../escape.json",
    "https://other.test/a.json",
    `/implementation-code/${item.reference.sha256}.json`,
  ])
    await assert.rejects(
      loadCodeAsset({ ...item.reference, path }, base, async () => {
        throw Error("must not fetch");
      }),
      /verified/,
    );
  await loadCodeAsset(item.reference, base, respond(item.body));
  await assert.rejects(
    loadCodeAsset(
      { ...item.reference, sourcePath: "other.jsonld" },
      base,
      respond(item.body),
    ),
    /verified/,
  );
});
