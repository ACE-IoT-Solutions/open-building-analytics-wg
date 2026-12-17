/** Metadata/byte-presentation mechanics only; no scientific evaluator. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { createHash } from "node:crypto";
import {
  available,
  status,
  examples,
  identity,
  wellFormed,
  pinnedBytes,
} from "../src/lib/chilled-water/presentation";
import { realRule, manifest } from "./fixtures/chilled-water-workspace-rule";
import { PROFILE_ID } from "../src/lib/chilled-water/protocol";
test("CHW actual qualified metadata is distinct from global/native sample capability", () => {
  const rule = realRule(),
    before = structuredClone(rule);
  assert.equal(available(rule), true);
  assert.deepEqual(rule, before);
  for (const change of [
    (r: ReturnType<typeof manifest>) => {
      r.id = "openfdd.chw-01";
    },
    (r: ReturnType<typeof manifest>) => {
      r.implementations.rust.status = "implemented";
    },
    (r: ReturnType<typeof manifest>) => {
      r.implementations.rust.profiles[PROFILE_ID].status = "not_implemented";
    },
    (r: ReturnType<typeof manifest>) => {
      r.implementations.rust.profiles[PROFILE_ID].conformanceLevel = true;
    },
    (r: ReturnType<typeof manifest>) => {
      r.implementations.rust.profiles[PROFILE_ID].membershipManifest.sha256 =
        "0".repeat(64);
    },
    (r: ReturnType<typeof manifest>) => {
      r.pipeline.chilledWaterLowDelta.sourceCommit = "other";
    },
  ]) {
    const value = structuredClone(rule);
    change(value);
    assert.equal(available(value), false);
  }
});
test("all66 exact three-file projections match qualified independent membership", () => {
  const rule = realRule();
  const inventory = examples(rule, manifest());
  assert.equal(inventory.length, 66);
  assert.equal(new Set(inventory.map((row) => row.kind)).size, 7);
  for (const change of [
    (r: ReturnType<typeof manifest>) => {
      r.cases[1] = r.cases[0];
    },
    (r: ReturnType<typeof manifest>) => {
      r.cases[0].ruleId = "openfdd.oa-1";
    },
    (r: ReturnType<typeof manifest>) => {
      r.cases[0].request.sha256 = "0".repeat(64);
    },
  ]) {
    const value = manifest();
    change(value);
    assert.throws(() => examples(rule, value));
  }
  const changed = realRule();
  changed.chilledWaterPresentation!.examples[0]!.files.push({
    name: "extra",
    url: "x",
    sha256: "0".repeat(64),
  });
  assert.throws(() => examples(changed, manifest()));
});
test("identity and Unicode presentation preserve null, empty, text-null and scalar transport", () => {
  assert.deepEqual([null, "", "null", " A \u{1f680}"].map(identity), [
    "NULL",
    '""',
    '"null"',
    '" A 🚀"',
  ]);
  assert(wellFormed("🚀"));
  assert(wellFormed('"\\ud800"'));
  assert(!wellFormed("\ud800"));
  assert(!wellFormed("\udfff"));
});
test("SHA-checked asset loader preserves every byte including CRLF, Unicode and exponent lexemes", async () => {
  const before = globalThis.fetch;
  const raw = new TextEncoder().encode(
    '{\r\n"x":-0,"tiny":-1e-400,"name":"🚀"\r\n}',
  );
  globalThis.fetch = async () => new Response(raw);
  try {
    const reference = {
      url: "./fixture",
      sha256: createHash("sha256").update(raw).digest("hex"),
    };
    assert.deepEqual(await pinnedBytes(reference), raw);
    await assert.rejects(
      pinnedBytes({ ...reference, sha256: "0".repeat(64) }),
      /checksum/,
    );
  } finally {
    globalThis.fetch = before;
  }
});

test("semantic native refusals are announced once by the polite status instead of success", () => {
  assert.equal(
    status(false, {
      token: "native-refusal",
      mode: "refusal",
      total: 0,
      error: {
        code: "source_execution_error",
        path: "",
        message: "source error",
        sqlState: "22003",
      },
    }),
    "Native request refused: source_execution_error; no partial group result.",
  );
  assert.equal(
    status(false, { token: "success", mode: "batch", total: 1 }),
    "Complete native result ready.",
  );
  assert.equal(status(false), "No current native result.");
  assert.equal(status(true), "Working locally…");
});
