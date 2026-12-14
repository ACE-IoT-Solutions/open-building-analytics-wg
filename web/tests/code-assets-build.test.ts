import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import {
  readFileSync,
  mkdtempSync,
  writeFileSync,
  readdirSync,
  rmSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import test from "node:test";
const { cdlAsset, sourceLines, synchronizeCodeAssets } =
  await import("../../scripts/code-assets.mjs");
test("CDL is highlighted as JSON with a bounded preview and complete source", () => {
  const source =
    JSON.stringify(
      { values: Array.from({ length: 240 }, (_, i) => `Δ${i}`) },
      null,
      2,
    ) + "\r\n";
  let highlighted = "";
  const built = cdlAsset("packages/cdl/test.jsonld", source, {
    codeToHtml(input: string, options: { lang: string }) {
      highlighted = input;
      assert.equal(options.lang, "json");
      return "<pre>escaped</pre>";
    },
  });
  assert.equal(built.payload.source, source);
  assert.equal(built.payload.previewLineCount, 200);
  assert.equal(highlighted.split("\n").length, 200);
  assert.equal(
    built.reference.sha256,
    createHash("sha256").update(built.encoded).digest("hex"),
  );
  assert.equal(built.reference.bytes, Buffer.byteLength(built.encoded));
  assert.equal(built.reference.sourceBytes, Buffer.byteLength(source));
  assert.deepEqual(sourceLines("a\r\nb\r\n"), ["a", "b"]);
});
test("actual generated rule contains reference without inline CDL text or highlight", () => {
  const rule = JSON.parse(
    readFileSync(
      new URL(
        "../src/data/generated/rule-g36.mzvav.fc06.json",
        import.meta.url,
      ),
      "utf8",
    ),
  );
  assert.equal(rule.code.cdl, undefined);
  assert.equal(rule.codeHtml.cdl, undefined);
  assert.equal(rule.codeAssets.cdl.previewLineCount, 200);
});

test("asset drift checks are read-only; generation cleans only obsolete JSON assets", () => {
  const path = mkdtempSync(join(tmpdir(), "oba-code-assets-"));
  const directory = pathToFileURL(path + "/");
  const expected = new Map([["current.json", "exact bytes"]]);
  try {
    assert.throws(
      () => synchronizeCodeAssets(directory, expected, true),
      /Stale/,
    );
    assert.deepEqual(readdirSync(path), []);
    synchronizeCodeAssets(directory, expected, false);
    writeFileSync(join(path, "obsolete.json"), "old");
    writeFileSync(join(path, "keep.txt"), "unowned");
    assert.throws(
      () => synchronizeCodeAssets(directory, expected, true),
      /Obsolete/,
    );
    assert.equal(readFileSync(join(path, "obsolete.json"), "utf8"), "old");
    synchronizeCodeAssets(directory, expected, false);
    assert.deepEqual(readdirSync(path).sort(), ["current.json", "keep.txt"]);
    synchronizeCodeAssets(directory, expected, true);
    writeFileSync(join(path, "current.json"), "changed");
    assert.throws(
      () => synchronizeCodeAssets(directory, expected, true),
      /Stale/,
    );
    assert.equal(readFileSync(join(path, "current.json"), "utf8"), "changed");
  } finally {
    rmSync(path, { recursive: true, force: true });
  }
});

test("all sixteen deferred payloads preserve their exact canonical graph bytes", () => {
  for (const id of [
    ...Array.from(
      { length: 15 },
      (_, i) => `g36.mzvav.fc${String(i + 1).padStart(2, "0")}`,
    ),
    "oba.sensor.flatline",
  ]) {
    const rule = JSON.parse(
      readFileSync(
        new URL(`../src/data/generated/rule-${id}.json`, import.meta.url),
        "utf8",
      ),
    );
    const ref = rule.codeAssets.cdl;
    const body = readFileSync(
      new URL(`../public/${ref.path}`, import.meta.url),
    );
    assert.equal(createHash("sha256").update(body).digest("hex"), ref.sha256);
    const payload = JSON.parse(body.toString("utf8"));
    assert.equal(
      payload.source,
      readFileSync(
        new URL(`../../${rule.implementations.cdl.path}`, import.meta.url),
        "utf8",
      ),
    );
    assert.equal(payload.syntax, "json");
    assert.ok(payload.previewLineCount <= 200);
    assert.equal(rule.code.cdl, undefined);
    assert.equal(rule.codeHtml.cdl, undefined);
  }
});
