import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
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
    for (const href of Object.values(vectors.vectors[0].links) as string[])
      expect(
        (await request.get(new URL(href, indexResponse.url()).href)).ok(),
      ).toBeTruthy();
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
