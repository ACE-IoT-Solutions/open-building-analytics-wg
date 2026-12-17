import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";

const root = new URL("../../../", import.meta.url);
const manifest = JSON.parse(
  readFileSync(
    new URL("spec/evaluation-profiles/_generated/cw3-primary-v1.json", root),
    "utf8",
  ),
);
for (const slug of ["cw-apr-1", "cw-fan-1", "cw-opt-1"]) {
  test(`${slug} exposes seven original cases without browser evaluation`, async ({
    page,
    request,
  }) => {
    await page.addInitScript(() => {
      (window as unknown as { cwWorkers: number }).cwWorkers = 0;
      const OriginalWorker = window.Worker;
      window.Worker = new Proxy(OriginalWorker, {
        construct(target, args) {
          (window as unknown as { cwWorkers: number }).cwWorkers++;
          return Reflect.construct(target, args);
        },
      });
    });
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
      await page.goto(`/#rules/openfdd.${slug}`);
    const examples = page.getByRole("region", {
      name: "Read-only condenser-water hand examples",
    });
    await expect(examples).toBeVisible();
    await expect(
      page.getByRole("region", { name: "Condenser-water measurement context" }),
    ).toBeVisible();
    await expect(examples.getByRole("combobox").locator("option")).toHaveCount(
      7,
    );
    await expect(
      page.getByRole("button", { name: /evaluate|run example/i }),
    ).toHaveCount(0);
    const cases = manifest.cases.filter(
      (row: { ruleId: string }) => row.ruleId === `openfdd.${slug}`,
    );
    expect(cases).toHaveLength(7);
    for (const [index, row] of cases.entries()) {
      await examples.getByRole("combobox").selectOption(String(index));
      for (const name of ["case", "request", "expected"]) {
        const href = await examples
          .getByRole("link", { name: `Download ${name}.json` })
          .getAttribute("href");
        const response = await request.get(href!);
        expect(response.ok()).toBeTruthy();
        const raw = await response.body();
        expect(raw).toEqual(readFileSync(new URL(row[name].path, root)));
        expect(createHash("sha256").update(raw).digest("hex")).toBe(
          row[name].sha256,
        );
      }
    }
    expect(
      await page.evaluate(
        () => (window as unknown as { cwWorkers: number }).cwWorkers,
      ),
    ).toBe(0);
    expect(errors).toEqual([]);
  });
}
