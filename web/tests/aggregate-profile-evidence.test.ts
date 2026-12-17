import assert from "node:assert/strict";
import { test } from "node:test";
import { createServer } from "vite";
import { fileURLToPath } from "node:url";
import { readFileSync } from "node:fs";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
import {
  aggregateEvidence,
  oaAuthorityId,
  oaOutputId,
  oaProfileId,
  profileLanguages,
  profileReportHref,
} from "../src/lib/aggregateProfileEvidence";
/** Rendering mechanics only, not an executed conformance report. */
function mechanicsRules() {
  return [
    {
      id: "openfdd.oa-1",
      languages: { python: { status: "not implemented" } },
      profiles: {
        [oaProfileId]: {
          authorityId: oaAuthorityId,
          outputContractId: oaOutputId,
          conformanceLevel: 1,
          languages: Object.fromEntries(
            profileLanguages.map((language) => [
              language,
              {
                status: ["python", "rust"].includes(language)
                  ? "verified"
                  : "not implemented",
                casesPassed: ["python", "rust"].includes(language) ? 101 : 0,
                casesRequired: 101,
                reason: "Rendering mechanics fixture only",
                reports: ["python", "rust"].includes(language)
                  ? [`oa1-${language}.json`]
                  : [],
              },
            ]),
          ),
        },
      },
    },
  ];
}
test("aggregate metadata stays separate from global cells without SZ stateScope", () => {
  const rules = mechanicsRules();
  const before = structuredClone(rules);
  const evidence = aggregateEvidence(rules);
  assert.equal(evidence?.conformanceLevel, 1);
  assert.equal(evidence?.languages.python.casesPassed, 101);
  assert.equal(evidence?.languages.r.status, "not implemented");
  assert.deepEqual(rules, before);
  assert.equal(rules[0].languages.python.status, "not implemented");
});
test("foreign, wrong-level, incomplete and zero-of-zero evidence cannot verify", () => {
  assert.equal(aggregateEvidence([]), null);
  for (const [key, value] of [
    ["conformanceLevel", 2],
    ["authorityId", "foreign"],
    ["outputContractId", "foreign"],
  ] as const) {
    const rules = mechanicsRules();
    Object.assign(rules[0].profiles[oaProfileId], { [key]: value });
    assert.equal(aggregateEvidence(rules), null);
  }
  for (const [passed, required] of [
    [0, 0],
    [100, 101],
    [101, 102],
  ]) {
    const rules = mechanicsRules();
    rules[0].profiles[oaProfileId].languages.python.casesPassed = passed;
    rules[0].profiles[oaProfileId].languages.python.casesRequired = required;
    assert.equal(aggregateEvidence(rules), null);
  }
  const foreign = mechanicsRules();
  foreign[0].profiles[oaProfileId].languages.r.status = "verified";
  assert.equal(aggregateEvidence(foreign), null);
  assert.equal(profileReportHref("../elsewhere.json"), null);
  assert.equal(profileReportHref("https://example.com/report.json"), null);
  assert.equal(
    profileReportHref("oa1-python.json"),
    "./conformance/profile-results/oa1-python.json",
  );
});
test("actual matrix and rendering fixtures preserve global contract statuses", async () => {
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Component } = await server.ssrLoadModule(
      "/src/components/AggregateProfileEvidence.vue",
    );
    const html = await renderToString(
      h(Component, { rules: mechanicsRules() }),
    );
    assert.match(html, /OA aggregate profile — Level 1/);
    assert.equal([...html.matchAll(/data-profile-language=/g)].length, 6);
    assert.equal([...html.matchAll(/101 \/ 101/g)].length, 2);
    assert.match(html, /oa1-python.json/);
    assert.match(html, /oa1-rust.json/);
    assert.doesNotMatch(html, /stateScope|classifier|Evaluate/);
    const actual = JSON.parse(
      readFileSync(
        new URL("../public/conformance.json", import.meta.url),
        "utf8",
      ),
    );
    const before = structuredClone(actual);
    assert.match(
      await renderToString(h(Component, { rules: actual.rules })),
      /all six target languages/,
    );
    assert.deepEqual(actual, before);
    const missing = await renderToString(h(Component, { rules: [] }));
    assert.match(missing, /Current aggregate profile evidence is unavailable/);
    assert.doesNotMatch(missing, />verified</);
  } finally {
    await server.close();
  }
});
