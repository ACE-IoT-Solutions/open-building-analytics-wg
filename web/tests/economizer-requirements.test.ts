import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import mapping from "../src/data/economizer-requirements.json";
import { runtimeEvidence } from "../src/lib/economizerRequirements";
import type { Catalog } from "../src/lib/catalog";
const read = (path: string) =>
  JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const catalog = read("../public/rules.json") as Catalog;

test("C6 runtime statements agree with all seventeen cards and catalog evidence", () => {
  const cards = readdirSync(new URL("../../rules/aircx/", import.meta.url)).map(
    (folder) => read(`../../rules/aircx/${folder}/card.yaml`),
  );
  assert.equal(cards.length, 17);
  for (const card of cards) {
    assert.equal(card.status, "draft");
    const rule = catalog.rules.find((rule) => rule.id === card.id)!;
    assert.ok(rule);
    for (const language of ["python", "rust", "r", "sql"]) {
      assert.equal(card.implementations[language].status, "implemented");
      // Implementation availability does not make a saved report current. The
      // display must retain the catalog's stale/failing evidence as well.
      assert.equal(
        rule.verifiedLanguages.includes(language),
        rule.verification[language].status === "verified",
      );
      assert.ok(
        runtimeEvidence(rule).includes(
          `${language}: ${rule.verification[language].status.replaceAll("_", " ")}`,
        ),
      );
    }
    assert.equal(
      card.implementations.sql.path,
      `packages/sql/aircx/rules/${card.id.slice("aircx.".length)}.sql`,
    );
    for (const language of ["axon", "cdl"])
      assert.equal(card.implementations[language].status, "not_implemented");
  }
  assert.match(mapping.scope, /definitions remain draft/);
  assert.match(mapping.scope, /Current implementation evidence/);
});

test("five category links retain screening limits, intake-only source and damper gap", () => {
  assert.equal(mapping.categories.length, 5);
  for (const category of mapping.categories) {
    assert.ok(category.relatedRules.length);
    for (const id of category.relatedRules) {
      const rule = catalog.rules.find((rule) => rule.id === id);
      assert.ok(rule, id);
      for (const language of ["python", "rust", "r", "sql"])
        assert.ok(
          runtimeEvidence(rule).includes(
            `${language}: ${rule.verification[language].status.replaceAll("_", " ")}`,
          ),
        );
    }
  }
  const damper = mapping.categories.find((category) => category.id === "4")!;
  assert.match(damper.coverage, /Indirect.*coverage gap/);
  assert.match(damper.limits, /No measured actuator-response/);
  assert.match(
    mapping.ieccStatus,
    /final 2024 IECC clause has not been verified/,
  );
  const source = read("../../spec/sources.json").sources.find(
    (source: { id: string }) => source.id === mapping.sourceId,
  );
  assert.equal(source.status, "reviewed-source-intake-only");
  assert.equal(source.url, mapping.sourceUrl);
  assert.match(mapping.sourceReview, /limited to intake/);
  assert.match(mapping.scope, /do not verify a legal clause/);
});

test("runtime labels preserve catalog status and missing evidence without inference", () => {
  const rule = catalog.rules.find((rule) => rule.id.startsWith("aircx.econ."))!;
  for (const [language, evidence] of Object.entries(rule.verification))
    assert.ok(
      runtimeEvidence(rule).includes(
        `${language}: ${evidence.status.replaceAll("_", " ")}`,
      ),
    );
  assert.match(runtimeEvidence(undefined), /unavailable/);
  assert.match(
    runtimeEvidence({
      ...rule,
      verification: {
        python: { ...rule.verification.python, status: "not_implemented" },
      },
    }),
    /python: not implemented/,
  );
});

test("runtime labels retain verified and failing stale evidence as distinct states", () => {
  const rule = catalog.rules.find((rule) => rule.id.startsWith("aircx.econ."))!;
  // Metadata fixtures only; no claim that a detector was executed by this test.
  const evidence = runtimeEvidence({
    ...rule,
    verification: {
      python: { ...rule.verification.python, status: "verified" },
      rust: {
        ...rule.verification.rust,
        status: "failing",
        reason: "stale report corpus digest",
      },
    },
  });
  assert.equal(evidence, "python: verified; rust: failing");
  assert.doesNotMatch(evidence, /rust: verified/);
});
