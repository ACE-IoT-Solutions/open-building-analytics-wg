import {
  positive,
  observeEconomizerWorker,
  nativeTransport,
  retainEvidence,
} from "./economizer-preview-client";
import { expect, test } from "@playwright/test";
import { fileURLToPath } from "node:url";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";
const corpus = fileURLToPath(
  new URL(
    "../../docs/evidence/openfdd-economizer-browser-w3-20261215/_generated/frozen-corpus/",
    import.meta.url,
  ),
);
const requests = readFileSync(`${corpus}/requests.jsonl`, "utf8")
  .trim()
  .split("\n");
const expected = readFileSync(`${corpus}/expectations.jsonl`, "utf8")
  .trim()
  .split("\n")
  .map((line) => JSON.parse(line).expected);
test.beforeEach(({ page }) => {
  observeEconomizerWorker(page);
});
test("public dedicated worker replays frozen 355 exact native cases", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  test.setTimeout(180000);
  await page.goto("./#rules/openfdd.econ-1");
  const actual = await nativeTransport(
    page,
    async (EconomizerEngine, requests) => {
      const engine = new EconomizerEngine();
      const results = [];
      for (const request of requests) {
        const rule = JSON.parse(request).ruleId;
        try {
          const snapshot = await engine.evaluate(rule, request);
          results.push(
            JSON.parse((await engine.export(snapshot.token)).resultJson),
          );
        } catch (error) {
          const value = error as Error & { code: string; sqlstate?: string };
          results.push({
            error: { code: value.code, sqlstate: value.sqlstate },
          });
        }
      }
      engine.close();
      return results;
    },
    requests,
  );
  await retainEvidence("actual355", actual);
  for (let index = 0; index < actual.length; index++)
    expect(actual[index], `frozen case ${index}`).toEqual(
      expected[index].error
        ? { error: expected[index].error }
        : expected[index],
    );
});
test("six pages retain dedicated workspace, keyboard and mobile accessibility", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (let number = 1; number <= 6; number++) {
    await page.goto(`./#rules/openfdd.econ-${number}`);
    const workspace = page.getByRole("region", {
      name: "Native economizer workspace",
    });
    await expect(workspace).toBeVisible();
    if (positive)
      await expect(
        workspace.getByRole("button", {
          name: "Evaluate native economizer",
          exact: true,
        }),
      ).toBeEnabled();
    else
      await expect(workspace.getByRole("alert")).toContainText(
        /not_implemented|unavailable/,
      );
    await workspace
      .getByRole("button", { name: "Clear economizer session" })
      .focus();
    await expect(
      workspace.getByRole("button", { name: "Clear economizer session" }),
    ).toBeFocused();
    const accessibility = await new AxeBuilder({ page })
      .include("#economizer-workspace")
      .analyze();
    expect(accessibility.violations).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  }
});

test("CSV native preflight wins over malformed input and rejects fragment injection", async ({
  page,
}) => {
  await page.goto("./#rules/openfdd.econ-1");
  const actual = await nativeTransport(
    page,
    async (EconomizerEngine, positive) => {
      const engine = new EconomizerEngine();
      const codes = [];
      for (const [ruleId, bindingJson, paramsJson] of [
        ["openfdd.unknown", "poison", "poison"],
        ["openfdd.econ-1", "{}", '{"pollSeconds":0}'],
        ["openfdd.econ-1", "{}", "{}"],
        ["openfdd.econ-1", '{},"params":{}', "{}"],
      ]) {
        try {
          await engine.csv({
            type: "csv",
            ruleId,
            bindingJson,
            paramsJson,
            bytes: new TextEncoder().encode('"unterminated').buffer,
            clock: "clock",
            identity: "",
            weatherClock: "",
          });
          codes.push("success");
        } catch (error) {
          codes.push((error as Error & { code: string }).code);
        }
      }
      engine.close();
      return { codes, positive };
    },
    positive,
  );
  expect(actual.codes[0]).toBe("unknown_rule");
  if (positive)
    expect(actual.codes.slice(1)).toEqual([
      "invalid_parameter",
      "invalid_binding",
      "invalid_binding",
    ]);
  else
    expect(actual.codes.slice(1)).toEqual([
      "not_implemented",
      "not_implemented",
      "not_implemented",
    ]);
});

test("100k CSV native evaluation, download, invalidation and local privacy", async ({
  page,
}) => {
  test.skip(
    !positive,
    "Requires isolated temporary native capability artifact",
  );
  test.setTimeout(180000);
  const request = JSON.parse(
    requests.find((line) => JSON.parse(line).ruleId === "openfdd.econ-2")!,
  );
  const roles = Object.keys(request.frame.columns);
  const row = roles
    .map((name) => request.frame.columns[name][0] ?? "")
    .join(",");
  const csv = Buffer.from(
    [
      `clock,equipment,${roles.join(",")}`,
      ...Array.from(
        { length: 100000 },
        (_, index) =>
          `${new Date(Date.UTC(2026, 0, 1) + index * 300000).toISOString()},01,${row}`,
      ),
    ].join("\n"),
  );
  request.economizerBinding.equipmentId = "01";
  await page.goto("./#rules/openfdd.econ-2");
  const workspace = page.getByRole("region", {
    name: "Native economizer workspace",
  });
  await expect(
    workspace.getByRole("button", {
      name: "Evaluate native economizer",
      exact: true,
    }),
  ).toBeEnabled();
  await workspace
    .getByLabel("Explicit economizer binding JSON", { exact: true })
    .fill(JSON.stringify(request.economizerBinding));
  await workspace
    .getByLabel("UTC calendar timestamp column", { exact: true })
    .fill("clock");
  await workspace
    .getByLabel("Equipment identity column (optional)", { exact: true })
    .fill("equipment");
  const outbound: string[] = [];
  page.on("request", (request) => {
    if (!/^(blob|data):/.test(request.url())) outbound.push(request.url());
  });
  const start = Date.now();
  await workspace.getByLabel("History CSV", { exact: true }).setInputFiles({
    name: "qualified-100k.csv",
    mimeType: "text/csv",
    buffer: csv,
  });
  await workspace
    .getByRole("button", { name: "Evaluate native economizer", exact: true })
    .click();
  const responseStart = Date.now();
  await workspace
    .getByRole("button", { name: "Clear economizer session" })
    .focus();
  const responseMs = Date.now() - responseStart;
  expect(responseMs).toBeLessThan(250);
  await expect(
    workspace.getByText("100000 original observations", { exact: false }),
  ).toBeVisible({ timeout: 120000 });
  const elapsedMs = Date.now() - start;
  expect(elapsedMs).toBeLessThan(60000);
  expect(await workspace.locator("*").count()).toBeLessThan(1000);
  await workspace
    .getByLabel("Original observation index (zero based)")
    .fill("99999");
  await expect(
    workspace.getByRole("cell", { name: "99999", exact: true }),
  ).toBeVisible();
  const downloadPromise = page.waitForEvent("download");
  await workspace
    .getByRole("button", { name: "Download exact native result JSON" })
    .click();
  const result = JSON.parse(
    readFileSync((await (await downloadPromise).path())!, "utf8"),
  );
  expect(Object.keys(result).sort()).toEqual([
    "confirmed",
    "profileId",
    "raw",
    "sourceSummary",
    "summary",
  ]);
  expect(result.raw).toHaveLength(100000);
  expect(result.confirmed).toHaveLength(100000);
  expect(outbound).toEqual([]);
  await workspace
    .getByLabel("Parameter overrides JSON", { exact: true })
    .fill('{"pollSeconds":300}');
  await expect(
    workspace.getByRole("button", {
      name: "Download exact native result JSON",
    }),
  ).toBeDisabled();
  await expect(
    workspace.getByRole("region", { name: "Exact native economizer result" }),
  ).toHaveCount(0);
  await retainEvidence("capacity", {
    rows: 100000,
    csvBytes: csv.length,
    elapsedMs,
    outboundRequests: outbound.length,
    downloadKeys: Object.keys(result),
  });
});

test("history, parameter, role, identity and weather edits invalidate native snapshots", async ({
  page,
}) => {
  test.skip(
    !positive,
    "Requires isolated temporary native capability artifact",
  );
  const request = JSON.parse(
    requests.find((line) => JSON.parse(line).ruleId === "openfdd.econ-3")!,
  );
  const roles = Object.keys(request.frame.columns);
  const csv = Buffer.from(
    [
      `clock,identity,${roles.join(",")}`,
      ...request.frame.timestamps.map(
        (clock: string, index: number) =>
          `${clock},${request.economizerBinding.equipmentId},${roles.map((name) => request.frame.columns[name][index] ?? "").join(",")}`,
      ),
    ].join("\n"),
  );
  await page.goto("./#rules/openfdd.econ-3");
  const workspace = page.getByRole("region", {
    name: "Native economizer workspace",
  });
  const evaluate = workspace.getByRole("button", {
    name: "Evaluate native economizer",
    exact: true,
  });
  await expect(evaluate).toBeEnabled();
  const binding = workspace.getByLabel("Explicit economizer binding JSON", {
    exact: true,
  });
  await binding.fill(JSON.stringify(request.economizerBinding));
  await workspace
    .getByLabel("UTC calendar timestamp column", { exact: true })
    .fill("clock");
  const history = workspace.getByLabel("History CSV", { exact: true });
  const historyFile = {
    name: "qualified.csv",
    mimeType: "text/csv",
    buffer: csv,
  };
  await history.setInputFiles(historyFile);
  const result = workspace.getByRole("region", {
    name: "Exact native economizer result",
  });
  const download = workspace.getByRole("button", {
    name: "Download exact native result JSON",
  });
  for (const edit of [
    async () => {
      await history.setInputFiles(historyFile);
    },
    async () => {
      await binding.fill(
        JSON.stringify({ ...request.economizerBinding, sourceRoleColumns: {} }),
      );
    },
    async () => {
      await workspace
        .getByLabel("Equipment identity column (optional)", { exact: true })
        .fill("identity");
    },
    async () => {
      await workspace
        .getByLabel("Optional passive weather CSV", { exact: true })
        .setInputFiles({
          name: "weather.csv",
          mimeType: "text/csv",
          buffer: Buffer.from(
            "clock,weather_service_air_temperature\n2026-01-01T00:00:00Z,16",
          ),
        });
    },
    async () => {
      await workspace
        .getByLabel("Weather UTC calendar timestamp column", { exact: true })
        .fill("new_clock");
    },
  ]) {
    await binding.fill(JSON.stringify(request.economizerBinding));
    await workspace
      .getByLabel("Weather UTC calendar timestamp column", { exact: true })
      .fill("clock");
    await evaluate.click();
    await expect(result).toBeVisible();
    await edit();
    await expect(result).toHaveCount(0);
    await expect(download).toBeDisabled();
  }
  await workspace
    .getByLabel("Weather UTC calendar timestamp column", { exact: true })
    .fill("clock");
  await evaluate.click();
  const view = workspace.getByRole("region", {
    name: "Observation-index native result view",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  const token = await view.getAttribute("data-token");
  await workspace
    .getByLabel("Parameter overrides JSON", { exact: true })
    .fill('{"pollSeconds":301}');
  await expect(view).not.toHaveAttribute("data-token", token!);
  await expect(view).toHaveAttribute("data-view-index", "0");
  await expect(download).toBeEnabled();
});

test("all other rule pages retain their teaching headings and no economizer workspace", async ({
  page,
}) => {
  test.setTimeout(120000);
  const { readdirSync } = await import("node:fs");
  const files = readdirSync("src/data/generated").filter(
    (name) =>
      name.startsWith("rule-") && !name.startsWith("rule-openfdd.econ-"),
  );
  const expected = JSON.parse(
    readFileSync("src/data/generated/rules.json", "utf8"),
  )
    .map((rule: { id: string }) => rule.id)
    .filter((id: string) => !id.startsWith("openfdd.econ-"));
  expect(
    files
      .map(
        (file) =>
          JSON.parse(readFileSync(`src/data/generated/${file}`, "utf8")).id,
      )
      .sort(),
  ).toEqual(expected.sort());
  for (const file of files) {
    const card = JSON.parse(readFileSync(`src/data/generated/${file}`, "utf8"));
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("heading", { level: 1, name: card.title, exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Equation", exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("region", { name: "Native economizer workspace" }),
    ).toHaveCount(0);
  }
});

test("all six pages display governing mathematics and populated symbols", async ({
  page,
}) => {
  for (let number = 1; number <= 6; number++) {
    await page.goto(`./#rules/openfdd.econ-${number}`);
    const equation = page.getByRole("region", {
      name: "Fault equation",
      exact: true,
    });
    await expect(equation).not.toContainText("source screening procedure");
    expect(await equation.locator(".katex-html .mrel").count()).toBeGreaterThan(
      0,
    );
    const symbols = page.getByRole("region", {
      name: "Symbols and quantities",
      exact: true,
    });
    expect(await symbols.locator("tbody tr").count()).toBeGreaterThan(0);
    await page
      .getByText("Worked-example derivation and notes", { exact: true })
      .click();
    const notes = page.locator("details").filter({
      has: page.getByText("Worked-example derivation and notes", {
        exact: true,
      }),
    });
    expect(await notes.locator(".katex-html").count()).toBeGreaterThan(0);
    for (const text of await notes.locator(".katex-html").allTextContents())
      expect(text.trim()).not.toBe("");
    expect(await notes.innerText()).not.toMatch(
      /\$\$|\\(?:land|lor|text|frac)\{/,
    );
  }
});
