import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import type { Catalog } from "../src/lib/catalog";

test("stable machine assets resolve under a mounted base with exact definitions", async ({
  page,
  request,
}) => {
  await page.goto("/mounted/#rules");
  await expect(page.locator(".catalog-cards article")).not.toHaveCount(0);
  const response = await request.get("/mounted/rules.json");
  const catalog = (await response.json()) as Catalog;
  for (const href of Object.values(catalog.links))
    expect(
      (await request.get(new URL(href, response.url()).href)).ok(),
    ).toBeTruthy();
  for (const rule of catalog.rules) {
    const definition = await (
      await request.get(new URL(rule.links.definition, response.url()).href)
    ).json();
    expect(definition.id).toBe(rule.id);
    expect(definition.revision).toBe(rule.revision);
    const indexResponse = await request.get(
      new URL(rule.links.vectors, response.url()).href,
    );
    const vectors = await indexResponse.json();
    expect(vectors.vectors.length).toBe(rule.vectorCount);
    if (vectors.vectors.length) {
      for (const href of Object.values(vectors.vectors[0].links) as string[])
        expect(
          (await request.get(new URL(href, indexResponse.url()).href)).ok(),
        ).toBeTruthy();
    } else if (rule.id === "openfdd.oa-1") {
      expect(definition.pipeline.minimumOutdoorAir.conformanceLevel).toBe(1);
      const profile = await (
        await request.get("/mounted/minimum-oa/index.json")
      ).json();
      expect(profile.profileId).toBe(
        definition.pipeline.minimumOutdoorAir.profileId,
      );
      expect(profile.examples).toHaveLength(101);
      for (const name of ["case", "request", "expected"]) {
        const asset = profile.examples[0][name];
        const actual = await request.get(
          new URL(asset.url, response.url()).href,
        );
        expect(actual.ok()).toBe(true);
        expect(await actual.body()).toEqual(
          readFileSync(resolve("..", asset.path)),
        );
      }
    } else if (
      ["openfdd.cw-apr-1", "openfdd.cw-fan-1", "openfdd.cw-opt-1"].includes(
        rule.id,
      )
    ) {
      const policy = definition.pipeline.condenserWaterPrimary;
      expect(policy.conformanceLevel).toBe(2);
      const profile = await (
        await request.get(
          "/mounted/spec/evaluation-profiles/_generated/cw3-primary-v1.json",
        )
      ).json();
      expect(profile.profileId).toBe(policy.profileId);
      expect(profile.seriesSemantics).toBe("source-screening-booleans");
      const own = profile.cases.filter(
        (row: { ruleId: string }) => row.ruleId === rule.id,
      );
      expect(own).toHaveLength(7);
      for (const name of ["case", "request", "expected"]) {
        const row = own[0];
        const actual = await request.get(
          `/mounted/vectors/${rule.id}/native/${row.caseId}/${name}.json`,
        );
        expect(actual.ok()).toBe(true);
        expect(await actual.body()).toEqual(
          readFileSync(resolve("..", row[name].path)),
        );
      }
    } else {
      const counts: Record<string, number> = {
        "openfdd.chw-1": 66,
        "openfdd.sched-1": 109,
        "openfdd.sched-247": 118,
        "openfdd.sched-motor-offhrs": 147,
        "openfdd.short-cycle": 151,
      };
      expect(Object.keys(counts)).toContain(rule.id);
      const aggregate = rule.id === "openfdd.chw-1";
      expect(
        aggregate
          ? definition.pipeline.chilledWaterLowDelta.conformanceLevel
          : definition.pipeline.scheduleRuntime.profileId,
      ).toBe(aggregate ? 1 : "openfdd-schedule-runtime-pg17.12-source-v1");
      const directory = resolve(
        "../rules/openfdd",
        rule.id.slice("openfdd.".length),
        aggregate ? "native-vectors" : "vectors",
      );
      const cases = readdirSync(directory).sort();
      expect(cases).toHaveLength(counts[rule.id]);
      for (const name of [
        "request.json",
        "expected.json",
        aggregate ? "case.json" : "authority.json",
      ]) {
        const href = `/mounted/vectors/${rule.id}/${aggregate ? "native/" : ""}${cases[0]}/${name}`;
        const actual = await request.get(href);
        expect(actual.ok(), href).toBe(true);
        expect(await actual.body()).toEqual(
          readFileSync(resolve(directory, cases[0], name)),
        );
      }
    }
  }
  for (const name of [
    "llms.txt",
    "agent-guide.html",
    "capabilities.json",
    "robots.txt",
    "sitemap.xml",
    "site.webmanifest",
  ]) {
    expect((await request.get(`/mounted/${name}`)).ok()).toBeTruthy();
  }
  await page.goto("/mounted/agent-guide.html");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Fetch the rule, then inspect its evidence",
  );
  const issues = (await new AxeBuilder({ page }).analyze()).violations.filter(
    (item) => ["serious", "critical"].includes(item.impact || ""),
  );
  expect(issues).toEqual([]);
});
