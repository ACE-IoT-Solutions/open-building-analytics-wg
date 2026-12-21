import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { emptyFilters, filterRules, type Catalog } from "../src/lib/catalog";
import { equipmentOptions } from "../src/lib/equipment";

const catalog = JSON.parse(
  readFileSync(new URL("../public/rules.json", import.meta.url), "utf8"),
) as Catalog;
const B = "https://brickschema.org/schema/Brick#";
const G = "http://data.ashrae.org/standard223/1.0/extensions/g36#";
const S = "http://data.ashrae.org/standard223#";
const selected = (id: string) =>
  filterRules(catalog.rules, { ...emptyFilters(), equipment: id }, new Set());

test("one AHU choice covers original aliases and narrower types", () => {
  const choices = equipmentOptions(
    catalog.equipmentVocabulary,
    catalog.rules,
  ).flatMap((group) => group.choices);
  assert.equal(new Set(choices.map((row) => row.id)).size, choices.length);
  assert.equal(
    choices.filter((row) => row.id === B + "Air_Handling_Unit").length,
    1,
  );
  assert.ok(
    !choices.some(
      (row) => row.label === "ahu" || row.label === "air-handling-unit",
    ),
  );
  const ids = new Set(selected(B + "Air_Handling_Unit").map((row) => row.id));
  for (const id of [
    "openfdd.sched-1",
    "apar.r01",
    "g36.mzvav.fc01",
    "g36.szvav.fc02",
    "aircx.air.high-duct-pressure",
  ])
    assert.ok(ids.has(id), id);
  assert.ok(!ids.has("g36.fcu.fc01"));
});

test("specific AHU discovery includes generic cards but excludes sibling types", () => {
  const ids = new Set(
    selected(G + "SingleZoneVAVAirHandlingUnit").map((row) => row.id),
  );
  assert.ok(ids.has("g36.szvav.fc02"));
  assert.ok(ids.has("openfdd.sched-1"));
  assert.ok(!ids.has("g36.mzvav.fc01"));
  assert.ok(!ids.has("apar.r01"));
});

test("search recognizes canonical equipment labels and ontology aliases", () => {
  for (const query of ["AHU", "air handling unit", "air-handler-unit"]) {
    const ids = new Set(
      filterRules(
        catalog.rules,
        { ...emptyFilters(), search: query },
        new Set(),
      ).map((row) => row.id),
    );
    assert.ok(ids.has("openfdd.sched-1"));
    assert.ok(ids.has("g36.mzvav.fc01"));
  }
  const heat = selected(S + "HeatPump");
  assert.ok(heat.some((row) => row.equipment.includes("heatpump")));
  assert.ok(heat.some((row) => row.equipment.includes("heat-pump")));
});

test("equipment discovery preserves original labels and never supplies missing inputs", () => {
  const before = JSON.stringify(catalog);
  const candidates = selected(B + "Air_Handling_Unit");
  assert.ok(candidates.some((row) => row.equipment.includes("ahu")));
  assert.ok(
    candidates.some((row) => row.equipment.includes("air-handling-unit")),
  );
  const ready = filterRules(
    candidates,
    { ...emptyFilters(), columnsOnly: true },
    new Set(),
  );
  assert.equal(ready.length, 0);
  assert.equal(JSON.stringify(catalog), before);
});
