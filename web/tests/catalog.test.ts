import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { performance } from "node:perf_hooks";
import {
  emptyFilters,
  filterRules,
  missingRoles,
  type Catalog,
  type CatalogRule,
} from "../src/lib/catalog";
const catalog = JSON.parse(
  readFileSync(new URL("../public/rules.json", import.meta.url), "utf8"),
) as Catalog;
const none = new Set<string>();
test("every catalog facet selects metadata without changing source", () => {
  const original = JSON.stringify(catalog);
  for (const rule of catalog.rules) {
    for (const [key, value] of [
      ["family", rule.family],
      ["equipment", rule.equipment[0]],
      ["category", rule.category],
      ["role", rule.requiredRoles[0]],
      ["status", rule.status],
      ["idea", rule.faultIdeas[0]],
    ]) {
      if (!value) continue;
      const filters = { ...emptyFilters(), [key]: value };
      assert.ok(
        filterRules(catalog.rules, filters, none).some(
          (item) => item.id === rule.id,
        ),
      );
    }
    for (const language of catalog.languages) {
      const matches = filterRules(
        [rule],
        { ...emptyFilters(), language },
        none,
      );
      assert.equal(
        matches.length,
        rule.verification[language].status === "verified" ? 1 : 0,
      );
    }
  }
  assert.equal(JSON.stringify(catalog), original);
});
test("column matching requires every declared name and never infers aliases", () => {
  for (const rule of catalog.rules) {
    const columns = new Set(rule.requiredRoles);
    assert.deepEqual(missingRoles(rule, columns), []);
    assert.equal(
      filterRules([rule], { ...emptyFilters(), columnsOnly: true }, columns)
        .length,
      1,
    );
    columns.delete(rule.requiredRoles[0]);
    columns.add("plausible_alias");
    assert.equal(
      filterRules([rule], { ...emptyFilters(), columnsOnly: true }, columns)
        .length,
      0,
    );
  }
});
test("case-insensitive search includes exact IDs, role names and fault ideas", () => {
  const first = catalog.rules.find(
    (rule) => rule.requiredRoles.length && rule.faultIdeas.length,
  )!;
  for (const query of [
    first.id.toUpperCase(),
    first.requiredRoles[0],
    first.faultIdeas[0],
  ]) {
    assert.ok(
      filterRules(
        catalog.rules,
        { ...emptyFilters(), search: query },
        none,
      ).some((rule) => rule.id === first.id),
    );
  }
  assert.equal(
    filterRules(
      catalog.rules,
      { ...emptyFilters(), search: "no_matching_rule_012345" },
      none,
    ).length,
    0,
  );
});
test("200 synthetic metadata records filter within one frame without domain evaluation", () => {
  const records: CatalogRule[] = Array.from({ length: 200 }, (_, index) => ({
    ...catalog.rules[index % catalog.rules.length],
    id: `fixture.rule.${index}`,
    title: `Synthetic catalog item ${index}`,
  }));
  const times: number[] = [];
  for (let i = 0; i < 100; i++) {
    const start = performance.now();
    const matches = filterRules(
      records,
      { ...emptyFilters(), search: "fixture.rule.199" },
      none,
    );
    times.push(performance.now() - start);
    assert.equal(matches.length, 1);
    assert.equal(matches[0].id, "fixture.rule.199");
  }
  times.sort((a, b) => a - b);
  assert.ok(times[94] < 16.7, `metadata p95 ${times[94]}ms`);
});
