import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { createServer } from "vite";
import { h } from "vue";
import { renderToString } from "vue/server-renderer";
import {
  zoneProfileEvidence,
  zoneProfileId,
} from "../src/lib/zoneProfileEvidence";

function rules() {
  return JSON.parse(
    readFileSync(
      new URL("../public/conformance.json", import.meta.url),
      "utf8",
    ),
  ).rules;
}
function profile(rows: ReturnType<typeof rules>) {
  return rows.find((row: { id: string }) => row.id === "openfdd.zone-co2-hi")
    .profiles[zoneProfileId];
}
function verifiedFixture() {
  const rows = rules();
  for (const row of rows) {
    const cell = row.profiles?.[zoneProfileId]?.languages.python;
    if (cell)
      Object.assign(cell, {
        status: "verified",
        casesPassed: cell.casesRequired,
        reports: ["zone-comfort-python.json"],
      });
  }
  return rows;
}
test("current saved Zone qualification presents all27 cases without changing global support", () => {
  const current = rules();
  const before = structuredClone(current);
  const result = zoneProfileEvidence(current);
  assert.equal(result?.length, 3);
  assert.deepEqual(
    result?.map((row) => [row.ruleId, row.casesPassed, row.casesRequired]),
    [
      ["openfdd.zone-co2-hi", 9, 9],
      ["openfdd.zone-rh", 8, 8],
      ["openfdd.zone-temp-sp", 10, 10],
    ],
  );
  assert.ok(
    result?.every((row) => row.status === "verified" && row.reports.length > 0),
  );
  assert.deepEqual(current, before);
});
test("missing, duplicate and mismatched metadata acquire no Zone badge", () => {
  assert.equal(zoneProfileEvidence([]), null);
  const duplicate = rules();
  duplicate.push(
    duplicate.find((row: { id: string }) => row.id === "openfdd.zone-co2-hi"),
  );
  assert.equal(zoneProfileEvidence(duplicate), null);
  const changes = [
    { authorityId: "foreign" },
    { outputContractId: "foreign" },
    { conformanceLevel: 1 },
    { seriesSemantics: "canonical-alarm" },
    { languages: { rust: { status: "verified" } } },
  ];
  for (const change of changes) {
    const current = rules();
    Object.assign(profile(current), change);
    assert.equal(zoneProfileEvidence(current), null);
  }
  for (const change of [
    { casesPassed: 8 },
    { casesRequired: 0, casesPassed: 0 },
    { casesPassed: true },
    { reports: [] },
    { reports: ["../foreign.json"] },
    { reports: ["cw3-python.json"] },
    { reports: ["x.json", "x.json"] },
    { status: { toString: () => "verified" } },
  ]) {
    const current = verifiedFixture();
    Object.assign(profile(current).languages.python, change);
    assert.equal(zoneProfileEvidence(current), null);
  }
  const foreign = rules();
  profile(foreign).languages.rust = profile(foreign).languages.python;
  assert.equal(zoneProfileEvidence(foreign), null);
  const promoted = rules();
  promoted.find(
    (row: { id: string }) => row.id === "openfdd.zone-co2-hi",
  ).languages.python.status = "verified";
  assert.equal(zoneProfileEvidence(promoted), null);
});
test("Zone panel renders verified fixture report links, cases and missing-evidence state without evaluation", async () => {
  const server = await createServer({
    root: fileURLToPath(new URL("..", import.meta.url)),
    server: { middlewareMode: true, hmr: { port: 0, host: "127.0.0.1" } },
    appType: "custom",
    optimizeDeps: { noDiscovery: true, entries: [] },
  });
  try {
    const { default: Component } = await server.ssrLoadModule(
      "/src/components/ZoneProfileEvidence.vue",
    );
    const html = await renderToString(
      h(Component, { rules: verifiedFixture() }),
    );
    assert.match(html, /Zone comfort — named Python evidence, Level 2/);
    for (const count of ["9 / 9", "8 / 8", "10 / 10"])
      assert.ok(html.includes(count));
    assert.match(html, /zone-comfort-python.json/);
    assert.match(html, /site commissioning require separate evidence/);
    assert.doesNotMatch(html, /<button|Evaluate/);
    const pendingRows = rules();
    for (const row of pendingRows) {
      const cell = row.profiles?.[zoneProfileId]?.languages.python;
      if (cell)
        Object.assign(cell, {
          status: "unverified",
          casesPassed: 0,
          reports: [],
          reason: "Rendering fixture only: awaiting installed qualification",
        });
    }
    const pending = await renderToString(h(Component, { rules: pendingRows }));
    assert.match(pending, /unverified/);
    assert.doesNotMatch(pending, /0 \/ 9/);
    const missing = await renderToString(h(Component, { rules: [] }));
    assert.match(missing, /Current Zone profile evidence is unavailable/);
    assert.doesNotMatch(missing, />verified</);
  } finally {
    await server.close();
  }
});
