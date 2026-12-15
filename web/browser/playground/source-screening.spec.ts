import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync, readdirSync } from "node:fs";
import { nativeProfiles } from "../../src/lib/playground/profiles";
import type { Evaluation } from "../../src/lib/playground/types";
import type { ScreeningBinding } from "../../src/lib/runtime";
import type { Rule } from "../../src/lib/generated/cards";
const cards: Rule[] = readdirSync("src/data/generated")
  .filter((p) => /^rule-openfdd\./.test(p))
  .map((p) => JSON.parse(readFileSync(`src/data/generated/${p}`, "utf8")))
  .filter((c) => "sourceScreening" in c.pipeline);
const profiles = nativeProfiles(cards);
expect(profiles).toHaveLength(6); // This suite requires the explicitly owned positive catalog.
const workerPath = `/assets/${readdirSync("dist/assets").find((p) => /^playground\.worker-.*\.js$/.test(p))!}`;

test("Source6 CSV binding, native priority, exact labels, export and invalidation", async ({
  page,
}) => {
  await page.goto("/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  const network: string[] = [];
  let ingress = false;
  await page.exposeFunction("csvIngressBegin", () => {
    ingress = true;
  });
  page.on("request", (r) => {
    if (ingress) network.push(r.url());
  });
  const actual = await page.evaluate(
    async ({ cards, profiles, workerPath }) => {
      const worker = new Worker(workerPath, { type: "module" });
      let sequence = 0;
      const pending = new Map<
        number,
        { resolve: (x: unknown) => void; reject: (x: Error) => void }
      >();
      worker.onmessage = ({ data }) => {
        const p = pending.get(data.requestId)!;
        pending.delete(data.requestId);
        if (data.error) p.reject(new Error(data.error));
        else p.resolve(data.result);
      };
      const request = <T = unknown>(type: string, payload: unknown = {}) =>
        new Promise<T>((resolve, reject) => {
          const requestId = ++sequence;
          pending.set(requestId, {
            resolve: (value) => resolve(value as T),
            reject,
          });
          worker.postMessage({ requestId, type, payload });
        });
      const error = async (operation: () => Promise<unknown>) => {
        try {
          await operation();
          return "accepted";
        } catch (e) {
          return String(e);
        }
      };
      await request("boot", { profiles });
      await (
        window as unknown as { csvIngressBegin: () => Promise<void> }
      ).csvIngressBegin();
      const card = cards.find((c) => c.id === "openfdd.ahu-ducthi")!;
      const vector = card.vectors.find((v) => v.case.id === "fault")!;
      if (!("screeningBinding" in vector.case))
        throw Error("Missing authored binding");
      const rows = structuredClone(vector.input);
      const headers = Object.keys(rows[0]);
      const csv = () =>
        [
          headers.join(","),
          ...rows.map((r) => headers.map((h) => r[h]).join(",")),
        ].join("\r\n");
      const load = () =>
        request("load", {
          bytes: new TextEncoder().encode(csv()).buffer,
          label: "authored.csv",
        });
      const mapping = {
        version: 1,
        equipment: card.equipment[0],
        timestamp: { column: "timestamp_utc", format: "iso" },
        roles: Object.fromEntries(
          [...card.roles.required, ...card.roles.optional]
            .filter((r) => headers.includes(r.name))
            .map((r) => [r.name, { column: r.name, unit: r.unit }]),
        ),
      };
      const binding = structuredClone(vector.case.screeningBinding);
      const job = {
        id: "source6",
        ruleId: card.id,
        params: {
          ...vector.case.params,
          pollSeconds: vector.case.pollSeconds!,
        },
        screeningBindingText: JSON.stringify(binding),
      };
      const assess = () => request("assess", { mapping, jobs: [job] });
      await load();
      const positive = (await assess()) as Evaluation;
      const exported = await request<ArrayBuffer[]>("export", { id: job.id });
      const csvResult = exported
        .map((b: ArrayBuffer) => new TextDecoder().decode(b))
        .join("");
      const evidence = await request<{
        sourceSummary: unknown;
        screeningBinding: ScreeningBinding;
      }>("export-evidence", { id: job.id });
      await request("invalidate");
      const stale = await error(() => request("export", { id: job.id }));
      // Same CSV contains status0, but its deliberately unmapped optional role must remain null.
      for (const row of rows) {
        row.supply_fan_operating_status = "0";
        row.supply_fan_command = "1";
      }
      delete binding.sourceRoleColumns.supply_fan_operating_status;
      job.screeningBindingText = JSON.stringify(binding);
      await load();
      const unmappedOptional = (await assess()) as Evaluation;
      binding.sourceRoleColumns.supply_fan_operating_status =
        "supply_fan_operating_status";
      job.screeningBindingText = JSON.stringify(binding);
      mapping.roles.supply_fan_operating_status.column = "";
      const mappedMissing = await error(assess);
      mapping.roles.supply_fan_operating_status.column =
        "supply_fan_operating_status";
      for (const row of rows) row.equipment_id = "01";
      binding.equipmentId = "1";
      job.screeningBindingText = JSON.stringify(binding);
      await load();
      const identity = await error(assess);
      for (const row of rows) row.timestamp_utc = "bad clock";
      await load();
      job.screeningBindingText = "{";
      job.params.confirmationSeconds = -1;
      const paramsFirst = await error(assess);
      job.params.confirmationSeconds = 0;
      const bindingFirst = await error(assess);
      binding.equipmentId = "01";
      job.screeningBindingText = JSON.stringify(binding);
      const clock = await error(assess);
      rows.forEach((row, i) => {
        row.timestamp_utc = `9999-12-31T23:59:58.00000${i}Z`;
      });
      await load();
      const plottingClock = await error(assess);
      const noPartialExport = await error(() =>
        request("export", { id: job.id }),
      );
      worker.terminate();
      return {
        positive,
        csvResult,
        evidence,
        stale,
        unmappedOptional,
        mappedMissing,
        identity,
        paramsFirst,
        bindingFirst,
        clock,
        noPartialExport,
        plottingClock,
        expected: vector.expected,
      };
    },
    { cards, profiles, workerPath },
  );
  expect(actual.positive.results[0].summary).toEqual(actual.expected.summary);
  expect(actual.evidence.sourceSummary).toEqual(actual.expected.sourceSummary);
  expect(actual.csvResult).toContain(
    "timestamp_unix_seconds,timestamp_utc_original,job,rule,raw,confirmed",
  );
  expect(
    actual.csvResult
      .trim()
      .split("\r\n")
      .slice(1)
      .every((line: string) => line.endsWith(",true,true")),
  ).toBe(true);
  expect(actual.evidence.screeningBinding.resolvedProofProvenance).toBeTruthy();
  expect(actual.stale).toContain("Evaluate before export");
  expect(actual.unmappedOptional.results[0].summary.status).toBe("fault");
  expect(actual.mappedMissing).toContain("Map required role");
  expect(actual.identity).toContain("invalid_input");
  expect(actual.paramsFirst).toContain("invalid_parameter");
  expect(actual.bindingFirst).toContain("invalid_binding");
  expect(actual.clock).toContain("invalid_timestamp");
  expect(actual.plottingClock).toContain("unsupported_clock");
  expect(actual.noPartialExport).toContain("Evaluate before export");
  expect(network).toEqual([]);
});

for (const theme of ["light", "dark"] as const)
  test(`Source6 authored CSV and exact summary mobile ${theme}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.emulateMedia({ colorScheme: theme });
    await page.goto("/#playground");
    await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
    await page.getByLabel("Bundled dataset").selectOption("openfdd.ahu-ducthi");
    await page.getByRole("button", { name: "Load bundled sample" }).click();
    await page.locator("details.configuration summary").click();
    await expect(
      page.getByLabel("Qualified Source screening binding (JSON)"),
    ).toHaveValue(/equipmentId/);
    await page.getByRole("checkbox").check();
    await page.getByRole("button", { name: "Run local screening" }).click();
    await expect(
      page.getByRole("heading", { name: "Original SQL screening summary" }),
    ).toBeVisible();
    const download = page.waitForEvent("download");
    await page
      .getByRole("button", {
        name: "Download qualified binding and source summary JSON",
      })
      .click();
    const stream = await (await download).createReadStream();
    const chunks = [];
    for await (const chunk of stream!) chunks.push(chunk);
    expect(
      JSON.parse(Buffer.concat(chunks).toString()).screeningBinding.equipmentId,
    ).toBe("AHU-six");
    const region = page.getByRole("region", {
      name: "Exact source summary",
      exact: true,
    });
    await region.focus();
    await expect(region).toBeFocused();
    const axe = await new AxeBuilder({ page }).analyze();
    expect(
      axe.violations.filter((v) => ["serious", "critical"].includes(v.impact!)),
    ).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page
      .getByLabel("Qualified Source screening binding (JSON)")
      .fill("{}");
    await expect(
      page.getByRole("heading", { name: "Screening results", exact: true }),
    ).toHaveCount(0);
  });

test("all six authored page examples use qualified native screening and exact source summaries", async ({
  page,
}) => {
  for (const card of cards) {
    await page.goto(`/#rules/${card.id}`);
    const example = page.locator("section.panel").filter({
      has: page.getByRole("heading", { name: "Try the rule", exact: true }),
    });
    await expect(example).toBeVisible();
    await example.getByRole("combobox").first().selectOption("fault");
    const vector = card.vectors.find((v) => v.case.id === "fault")!;
    await expect(example.getByRole("status")).toContainText(
      `${vector.expected.summary.status} · ${vector.expected.summary.faultSeconds} fault`,
    );
    await expect(
      example.getByRole("heading", { name: "Original SQL screening summary" }),
    ).toBeVisible();
    if (
      !("sourceSummary" in vector.expected) ||
      vector.expected.sourceSummary === null
    )
      throw Error("Fault example must have source summary");
    const table = example.getByRole("region", {
      name: "Exact source summary",
      exact: true,
    });
    for (const [key, value] of Object.entries(vector.expected.sourceSummary)) {
      const row = table
        .getByRole("rowheader", { name: key, exact: true })
        .locator("..");
      await expect(row.getByRole("cell")).toHaveText(
        value === null ? "null" : String(value),
      );
    }
  }
});
