/** Presentation/transport mechanics, not new scientific conformance evidence. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import {
  available,
  envelope,
  examples,
  wellFormed,
} from "../src/lib/minimum-oa/presentation";
const card = () =>
  JSON.parse(
    readFileSync(
      new URL("../../rules/openfdd/oa-1/card.yaml", import.meta.url),
      "utf8",
    ),
  );
test("OA availability is its exact profile, never the global native badge", () => {
  const source = card();
  const before = structuredClone(source);
  assert.equal(available(source), true);
  assert.deepEqual(source, before);
  for (const mutate of [
    (value: ReturnType<typeof card>) => {
      value.id = "openfdd.oa-01";
    },
    (value: ReturnType<typeof card>) => {
      value.implementations.rust.status = "implemented";
    },
    (value: ReturnType<typeof card>) => {
      value.implementations.rust.profiles[
        "openfdd-minimum-oa-postgres-16b34032-v1"
      ].conformanceLevel = true;
    },
    (value: ReturnType<typeof card>) => {
      value.implementations.rust.profiles[
        "openfdd-minimum-oa-postgres-16b34032-v1"
      ].stateScope = "derived-only-v1";
    },
    (value: ReturnType<typeof card>) => {
      value.implementations.rust.profiles[
        "openfdd-minimum-oa-postgres-16b34032-v1"
      ].path = "other.rs";
    },
  ]) {
    const value = card();
    mutate(value);
    assert.equal(available(value), false);
  }
});
test("display retains original exact decimals and full refusal fields", () => {
  const root = new URL(
    "../../rules/openfdd/oa-1/native-vectors/",
    import.meta.url,
  );
  const manifest = JSON.parse(
    readFileSync(
      new URL(
        "../../spec/evaluation-profiles/_generated/oa1-aggregate-v1.json",
        import.meta.url,
      ),
      "utf8",
    ),
  );
  for (const row of manifest.cases) {
    const raw = readFileSync(
      new URL(`${row.caseId.slice(4)}/expected.json`, root),
      "utf8",
    );
    assert.deepEqual(envelope(raw), JSON.parse(raw));
  }
  const raw = readFileSync(
    new URL("source-healthy-fraction20/expected.json", root),
    "utf8",
  );
  const changed = JSON.parse(raw);
  changed.aggregate.fault_hours = 0;
  assert.throws(() => envelope(JSON.stringify(changed)));
  changed.aggregate.fault_hours = "0.00000000000000000000";
  assert.equal(
    (envelope(JSON.stringify(changed)) as typeof changed).aggregate.fault_hours,
    "0.00000000000000000000",
  );
});
test("invalid literal UTF16 is detected without repair; escaped source text remains text", () => {
  assert.equal(wellFormed("\ud800"), false);
  assert.equal(wellFormed("\udfff"), false);
  assert.equal(wellFormed("\ud83d\ude00\u0000"), true);
  assert.equal(wellFormed(String.raw`{"ignored":"\ud800"}`), true);
});
test("case inventory rejects duplicates and foreign download paths", () => {
  const manifest = JSON.parse(
    readFileSync(
      new URL(
        "../../spec/evaluation-profiles/_generated/oa1-aggregate-v1.json",
        import.meta.url,
      ),
      "utf8",
    ),
  );
  const index = {
    ...manifest,
    schemaVersion: "oba-minimum-oa-browser-index-v1",
    membershipManifest: {
      path: "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json",
      sha256:
        "8aec5a684cdcf06924db26b3f03e93bf6555885419988e09932cd678e4533186",
    },
    examples: manifest.cases.map(
      (row: {
        caseId: string;
        kind: string;
        request: { sha256: string };
        expected: { sha256: string };
        case: { sha256: string };
      }) => ({
        id: row.caseId,
        kind: row.kind,
        ...Object.fromEntries(
          ["case", "request", "expected"].map((kind) => [
            kind,
            {
              url: `./minimum-oa/cases/${row.caseId.slice(4)}/${kind}.json`,
              sha256: row[kind as "case" | "request" | "expected"].sha256,
            },
          ]),
        ),
      }),
    ),
  };
  assert.equal(examples(index).length, 101);
  const duplicate = structuredClone(index);
  duplicate.examples[1] = duplicate.examples[0];
  assert.throws(() => examples(duplicate));
  index.examples[0].request.url = "https://example.com/request.json";
  assert.throws(() => examples(index));
});
