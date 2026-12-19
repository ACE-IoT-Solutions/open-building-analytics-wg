import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
import {
  utilityAggregateEvidence,
  utilityProfileId,
} from "../src/lib/utilityAggregateEvidence";

function currentRules() {
  return JSON.parse(
    readFileSync(
      new URL("../public/conformance.json", import.meta.url),
      "utf8",
    ),
  ).rules;
}

test("actual utility SQL proof remains distinct from global and native Python cells", () => {
  const rules = currentRules();
  const before = structuredClone(rules);
  const evidence = utilityAggregateEvidence(rules);
  assert.equal(evidence?.length, 2);
  for (const row of evidence || []) {
    assert.equal(row.languages.sql.status, "verified");
    assert.equal(row.languages.sql.casesPassed, 7);
    assert.equal(row.languages.python.status, "not implemented");
    const global = rules.find((r: { id: string }) => r.id === row.ruleId);
    assert.equal(global.languages.sql.status, "not implemented");
  }
  assert.deepEqual(rules, before);
});

test("foreign, missing, duplicate, partial and unsafe metadata cannot acquire a badge", () => {
  assert.equal(utilityAggregateEvidence([]), null);
  const mutations = [
    (p: Record<string, unknown>) => (p.authorityId = "foreign"),
    (p: Record<string, unknown>) => (p.outputContractId = "foreign"),
    (p: Record<string, unknown>) => (p.conformanceLevel = 2),
    (p: Record<string, unknown>) => (p.coverageName = "series"),
  ];
  for (const mutate of mutations) {
    const rules = currentRules();
    mutate(
      rules.find((r: { id: string }) => r.id === "openfdd.util-interval")
        .profiles[utilityProfileId],
    );
    assert.equal(utilityAggregateEvidence(rules), null);
  }
  for (const change of [
    { casesPassed: 6 },
    { casesRequired: 0, casesPassed: 0 },
    { reports: [] },
    { reports: ["../foreign.json"] },
    { status: { toString: () => "verified" } },
  ]) {
    const rules = currentRules();
    const row = rules.find(
      (r: { id: string }) => r.id === "openfdd.util-interval",
    );
    Object.assign(row.profiles[utilityProfileId].languages.sql, change);
    assert.equal(utilityAggregateEvidence(rules), null);
  }
  const duplicate = currentRules();
  duplicate.push(
    duplicate.find((r: { id: string }) => r.id === "openfdd.util-monthly"),
  );
  assert.equal(utilityAggregateEvidence(duplicate), null);
});

test("utility panel renders the real report and explicit aggregate limitations", async () => {
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Component } = await server.ssrLoadModule(
      "/src/components/UtilityAggregateEvidence.vue",
    );
    const html = await renderToString(h(Component, { rules: currentRules() }));
    assert.match(html, /Utility SI aggregate profile — Level 1/);
    assert.equal([...html.matchAll(/7 \/ 7/g)].length, 2);
    assert.match(html, /native Python arithmetic/);
    assert.match(html, /source proxy, not measured fault time/);
    assert.match(html, /utility-si-sql.json/);
    assert.doesNotMatch(html, /Evaluate|<button/);
    const missing = await renderToString(h(Component, { rules: [] }));
    assert.match(
      missing,
      /Current utility aggregate profile evidence is unavailable/,
    );
    assert.doesNotMatch(missing, />verified</);
  } finally {
    await server.close();
  }
});
