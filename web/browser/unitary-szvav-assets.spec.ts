/** Actual immutable downloads and explicit global-NIM/profile-available teaching UI; no evaluator substituted. */
import { expect, test } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
const root = new URL("../../", import.meta.url);
const files: {
  ruleId: string;
  id: string;
  name: string;
  source: string;
  url: string;
}[] = JSON.parse(
  execFileSync(
    "uv",
    [
      "run",
      "--frozen",
      "python",
      "-c",
      `
import json
from pathlib import Path
from conformance.unitary_szvav import BASE, cases
rows=[]
for c in cases(Path.cwd()):
 for n in ('request','expected','authority'):
  rows.append(dict(ruleId=c['ruleId'], id=c['id'], name=n, source=str(BASE/'cases'/c['id']/(n+'.json')), url='vectors/'+c['ruleId']+'/native/'+c['id']+'/'+n+'.json'))
print(json.dumps(rows))
`,
    ],
    { cwd: root, maxBuffer: 4 * 1024 * 1024 },
  ).toString(),
);
test("all759 published literals preserve frozen CURRENT bytes", async ({
  request,
}) => {
  expect(files).toHaveLength(759);
  for (let offset = 0; offset < files.length; offset += 12)
    await Promise.all(
      files.slice(offset, offset + 12).map(async (file) => {
        const response = await request.get(file.url);
        expect(response.ok(), file.url).toBe(true);
        expect(await response.body(), file.url).toEqual(
          readFileSync(new URL(file.source, root)),
        );
      }),
    );
});
test("published schema and v3 contract downloads preserve source bytes", async ({
  request,
}) => {
  const response = await request.get(
    "vectors/g36.szvav.fc02/native/index.json",
  );
  expect(response.ok()).toBe(true);
  const index = (await response.json()) as {
    contracts: { path: string; url: string }[];
  };
  expect(
    index.contracts.some((row) =>
      row.path.endsWith("amendments/v3/reason-policy.json"),
    ),
  ).toBe(true);
  for (const contract of index.contracts) {
    const literal = await request.get(contract.url);
    expect(literal.ok(), contract.path).toBe(true);
    expect(await literal.body(), contract.path).toEqual(
      readFileSync(new URL(contract.path, root)),
    );
  }
});
for (const n of Array.from({ length: 14 }, (_, i) => i + 2)) {
  const id = `g36.szvav.fc${String(n).padStart(2, "0")}`;
  test(`${id} profile source browsing hides legacy defaults and creates no worker`, async ({
    page,
  }) => {
    let workers = 0;
    page.on("worker", () => workers++);
    await page.goto("./#rules/" + id);
    await page
      .getByRole("radio", {
        name: "Derived raw profile v1",
        exact: true,
      })
      .check();
    const section = page.getByRole("region", {
      name: "SZVAV derived profile source examples",
      exact: true,
    });
    await expect(section).toContainText(
      "Global status remains not implemented",
    );
    await expect(section).toContainText(
      "Supplied-state execution is unsupported",
    );
    await expect(
      page.getByRole("heading", { name: "Equation", exact: true }),
    ).toHaveCount(0);
    await expect(
      page.getByRole("region", {
        name: "Parameter defaults and bounds",
        exact: true,
      }),
    ).toHaveCount(0);
    await expect(section.getByLabel("Original SZVAV request JSON")).toHaveValue(
      "",
    );
    await expect(section.getByLabel("Local SZVAV JSON file")).toBeVisible();
    await expect(
      section.getByRole("button", {
        name: "Evaluate native SZVAV",
        exact: true,
      }),
    ).toBeDisabled();
    await section
      .getByText("All original native examples and downloads", { exact: true })
      .click();
    const count = files.filter(
      (file) => file.ruleId === id && file.name === "request",
    ).length;
    await expect(
      section.getByRole("link", { name: "Original raw request", exact: true }),
    ).toHaveCount(count);
    expect(workers).toBe(0);
    await page
      .getByRole("radio", { name: "Legacy teaching view", exact: true })
      .check();
    await expect(
      page.getByRole("heading", { name: "Equation", exact: true }),
    ).toBeVisible();
    expect(workers).toBe(0);
  });
}

test("source links remain keyboard accessible at mobile200percent", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("./#rules/g36.szvav.fc06");
  await page.evaluate(() => {
    document.documentElement.style.zoom = "2";
  });
  const selector = page.getByRole("radio", {
    name: "Derived raw profile v1",
    exact: true,
  });
  await selector.focus();
  await selector.press("Space");
  const section = page.getByRole("region", {
    name: "SZVAV derived profile source examples",
    exact: true,
  });
  await expect(section).toContainText("Global status remains not implemented");
  await section
    .getByText("Recursive schemas, diagnostic policies and authority pins", {
      exact: true,
    })
    .click();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  const { default: AxeBuilder } = await import("@axe-core/playwright");
  const result = await new AxeBuilder({ page }).analyze();
  expect(result.violations).toEqual([]);
});
