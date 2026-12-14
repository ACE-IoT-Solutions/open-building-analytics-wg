import { expect, test } from "@playwright/test";
import { readFileSync, readdirSync, mkdirSync, writeFileSync } from "node:fs";
import type { Rule } from "../../src/lib/generated/cards";
const catalog: Rule[] = readdirSync("src/data/generated")
  .filter((p) => p.startsWith("rule-"))
  .map((p) => JSON.parse(readFileSync(`src/data/generated/${p}`, "utf8")))
  .filter(
    (card) =>
      card.specVersion === "0.2.0" &&
      !("profile" in card.pipeline) &&
      card.implementations.rust.status !== "not_implemented",
  );
if (catalog.length !== 16)
  throw new Error("Canonical baseline requires sixteen implemented cards");
const source: Rule[] = readdirSync("src/data/generated")
  .filter((p) => p.startsWith("rule-openfdd."))
  .map((p) => JSON.parse(readFileSync(`src/data/generated/${p}`, "utf8")));
const cards = [
  ...catalog.slice(0, 15),
  ...source.filter((c) =>
    [
      "openfdd.fc1",
      "openfdd.fc2",
      "openfdd.fc3",
      "openfdd.fc4",
      "openfdd.fc5",
    ].includes(c.id),
  ),
];
if (cards.length !== 20 || new Set(cards.map((c) => c.id)).size !== 20)
  throw new Error("Twenty distinct native rules required");
const roles = [
  ...new Map(
    cards.flatMap((c) => c.roles.required).map((r) => [r.name, r]),
  ).values(),
];
const rowValue = (name: string) =>
  name.includes("last_changed")
    ? "0"
    : name.includes("operating_state")
      ? "1"
      : name.includes("operating_status")
        ? "1"
        : name.includes("pressure_setpoint")
          ? "250"
          : name.includes("static_pressure")
            ? "100"
            : name.includes("command")
              ? "100"
              : name.includes("temperature")
                ? "20"
                : name.includes("flow_rate")
                  ? "1"
                  : "0";
const row = roles.map((r) => rowValue(r.name)).join(",");
const csv = Buffer.from(
  [
    ["clock", ...roles.map((r) => r.name)].join(","),
    ...Array.from(
      { length: 100_000 },
      (_, i) =>
        `${new Date((1767225600 + i * 60) * 1000).toISOString()},${row}`,
    ),
  ].join("\n"),
);
const csvPath = "/tmp/oba-playground-inputs/100000-source-rows.csv";
mkdirSync("/tmp/oba-playground-inputs", { recursive: true });
writeFileSync(csvPath, csv);
for (const count of [20])
  test(`100000 rows × ${count} configured jobs (20 distinct native rules including five Source batches), production UI`, async ({
    page,
  }) => {
    await page.goto("/#playground");
    await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
    const requests: string[] = [];
    page.on("request", (r) => requests.push(r.url()));
    await page.evaluate(() => {
      const w = window as unknown as {
        meter: {
          frames: number[];
          longTasks: { start: number; duration: number }[];
          ingress?: number;
          running: boolean;
          last: number;
          started: number;
        };
      };
      w.meter = {
        frames: [],
        longTasks: [],
        running: true,
        last: performance.now(),
        started: performance.now(),
      };
      document.querySelector('input[type="file"]')!.addEventListener(
        "change",
        () => {
          w.meter.ingress = performance.now();
        },
        { capture: true, once: true },
      );
      new PerformanceObserver((list) => {
        w.meter.longTasks.push(
          ...list
            .getEntries()
            .map((e) => ({ start: e.startTime, duration: e.duration })),
        );
      }).observe({ entryTypes: ["longtask"] });
      function frame(t: number) {
        w.meter.frames.push(t - w.meter.last);
        w.meter.last = t;
        if (w.meter.running) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    });
    const start = Date.now();
    await page.getByLabel("Local UTF-8 CSV").setInputFiles(csvPath);
    await page
      .getByRole("button", { name: "Check interface response" })
      .click();
    await expect(
      page.getByRole("button", {
        name: "Check interface response (1)",
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Loaded: 100000-source-rows.csv" }),
    ).toBeVisible();
    const parseWallMs = Date.now() - start;
    const parseMeter = await page.evaluate(() => {
      const w = window as unknown as {
        meter: {
          frames: number[];
          longTasks: { start: number; duration: number }[];
          ingress?: number;
          running: boolean;
        };
      };
      w.meter.running = false;
      return w.meter;
    });
    await page
      .getByRole("combobox", { name: "Equipment type", exact: true })
      .selectOption("air-handling-unit+multi-zone-vav-ahu+running-equipment");
    await page
      .getByRole("combobox", { name: "Timestamp column", exact: true })
      .selectOption("clock");
    await page
      .getByRole("combobox", { name: "Timestamp interpretation", exact: true })
      .selectOption("iso");
    for (let i = 0; i < count; i++) {
      await page
        .getByRole("combobox", { name: "Native rule", exact: true })
        .selectOption(cards[i % cards.length].id);
      await page.getByRole("button", { name: "Add configuration" }).click();
    }
    for (const role of roles)
      await page
        .getByRole("combobox", { name: `${role.name} column`, exact: true })
        .selectOption(role.name);
    await page.getByRole("checkbox").check();
    await page.evaluate(() => {
      const w = window as unknown as {
        meter: {
          frames: number[];
          longTasks: { start: number; duration: number }[];
          ingress?: number;
          running: boolean;
          last: number;
        };
      };
      w.meter.frames = [];
      w.meter.longTasks = [];
      w.meter.running = true;
      w.meter.last = performance.now();
      function frame(t: number) {
        w.meter.frames.push(t - w.meter.last);
        w.meter.last = t;
        if (w.meter.running) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    });
    const evaluateStart = Date.now();
    await page.getByRole("button", { name: "Run local screening" }).click();
    const responseStart = Date.now();
    await page
      .getByRole("button", { name: "Check interface response" })
      .click();
    const responseMs = Date.now() - responseStart;
    await expect(
      page.getByRole("heading", { name: "Screening results" }),
    ).toBeVisible({ timeout: 60_000 });
    const evaluateWallMs = Date.now() - evaluateStart;
    const evaluationMeter = await page.evaluate(() => {
      const w = window as unknown as {
        meter: {
          frames: number[];
          longTasks: { start: number; duration: number }[];
          ingress?: number;
          running: boolean;
        };
      };
      w.meter.running = false;
      return w.meter;
    });
    await expect(
      page
        .getByRole("region", { name: "Per-rule results" })
        .locator("tbody tr"),
    ).toHaveCount(count);
    expect(await page.locator("svg path.band").count()).toBeLessThanOrEqual(6);
    const download = page.waitForEvent("download");
    await page
      .getByRole("button", { name: "Download selected full CSV results" })
      .click();
    const stream = await (await download).createReadStream();
    const chunks = [];
    for await (const chunk of stream!) chunks.push(chunk);
    expect(
      Buffer.concat(chunks).toString().split("\r\n").filter(Boolean),
    ).toHaveLength(100001);
    expect(requests).toEqual([]);
    await page.getByLabel("Result configuration").selectOption({ index: 15 });
    await expect(
      page.getByRole("region", { name: "Actual native Source execution" }),
    ).toBeVisible();
    await expect(
      page.getByText(
        "Exact source summary strings; nulls and decimal scale are retained",
      ),
    ).toBeVisible();
    // Responsiveness is measured separately from worker elapsed time, with a generous interaction bound.
    expect(responseMs).toBeLessThan(250);
    const receipt = {
      rows: 100000,
      configuredJobs: count,
      distinctNativeRules: 20,
      sourceNativeRules: 5,
      parseWallMs,
      evaluateWallMs,
      responseMs,
      parse: parseMeter,
      evaluation: evaluationMeter,
      workerText: await page
        .locator("#playground-results-heading + p")
        .innerText(),
      noNetworkAfterIngress: requests,
      exportedOriginalRows: 100000,
      displayMaxPaths: 6,
    };
    mkdirSync("test-results/playground-source-capacity", { recursive: true });
    writeFileSync(
      `test-results/playground-source-capacity/${count}-jobs.json`,
      JSON.stringify(receipt, null, 2) + "\n",
    );
  });
