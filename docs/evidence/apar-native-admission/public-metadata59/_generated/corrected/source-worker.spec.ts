import type { RuleOutput } from "../src/lib/runtime";
import { test, expect } from "@playwright/test";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
const root = resolve(".."),
  cards = readdirSync(resolve(root, "rules"), { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .flatMap((entry) =>
      readdirSync(resolve(root, "rules", entry.name), { withFileTypes: true })
        .filter((entry) => entry.isDirectory())
        .map((entry) => entry.name)
        .flatMap((id) => {
          try {
            return [
              JSON.parse(
                readFileSync(
                  resolve(root, "rules", entry.name, id, "card.yaml"),
                  "utf8",
                ),
              ),
            ];
          } catch {
            return [];
          }
        }),
    );
const cases = cards
  .filter((c) => c.pipeline.profile)
  .flatMap((card) =>
    readdirSync(
      resolve(root, "rules/openfdd", card.id.split(".").at(-1), "vectors"),
    ).map((id) => {
      const folder = resolve(
        root,
        "rules/openfdd",
        card.id.split(".").at(-1),
        "vectors",
        id,
      );
      const definition = JSON.parse(
        readFileSync(resolve(folder, "case.json"), "utf8"),
      );
      const [head, ...rows] = readFileSync(resolve(folder, "input.csv"), "utf8")
        .trim()
        .split(/\r?\n/)
        .map((r) => r.split(","));
      return {
        ruleId: card.id,
        id: definition.id,
        clock: rows.map((r) => r[0]),
        columns: Object.fromEntries(
          head
            .slice(1)
            .map((name, i) => [
              name,
              rows.map((row) =>
                row[i + 1] === "" ? null : Number(row[i + 1]),
              ),
            ]),
        ),
        params: {
          ...definition.params,
          ...(definition.pollSeconds != null
            ? { pollSeconds: definition.pollSeconds }
            : {}),
        },
        expected: JSON.parse(
          readFileSync(resolve(folder, "expected.json"), "utf8"),
        ),
      };
    }),
  );

test("actual worker exposes the exact maintained catalog and evaluates all 413 Source witnesses", async ({
  page,
}) => {
  test.setTimeout(120000);
  expect(cards.length).toBeGreaterThan(0);
  expect(new Set(cards.map((card) => card.id)).size).toBe(cards.length);
  expect(cards.filter((card) => card.pipeline.profile)).toHaveLength(15);
  expect(cases).toHaveLength(413);
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("engine.worker")) url = worker.url();
  });
  await page.goto("/open-building-analytics-wg/#rules/openfdd.fc1");
  await expect(
    page.getByRole("region", { name: "Actual native Source execution" }),
  ).toBeVisible();
  expect(url).not.toBe("");
  const evidence = await page.evaluate(
    async ({ url, cases }) => {
      const worker = new Worker(url, { type: "module" });
      let next = 0;
      const pending = new Map<
        number,
        { resolve: (x: unknown) => void; reject: (x: Error) => void }
      >();
      worker.onmessage = ({ data }) => {
        const call = pending.get(data.requestId)!;
        pending.delete(data.requestId);
        if (data.error) call.reject(new Error(data.error));
        else call.resolve(data.result);
      };
      const request = (payload: Record<string, unknown>) =>
        new Promise<unknown>((resolve, reject) => {
          const requestId = ++next;
          pending.set(requestId, { resolve, reject });
          worker.postMessage({ ...payload, requestId });
        });
      try {
        const metadata = await request({ type: "list" }),
          results = [];
        for (const c of cases) {
          const output = (await request({
            type: "run",
            ruleId: c.ruleId,
            input: {
              timestamps: new Float64Array(),
              timestampsUtc: c.clock,
              columns: Object.fromEntries(
                Object.entries(c.columns).map(([k, v]) => [
                  k,
                  Float64Array.from(v as (number | null)[], (n) => n ?? NaN),
                ]),
              ),
            },
            params: c.params,
          })) as RuleOutput;
          results.push({
            ruleId: c.ruleId,
            id: c.id,
            raw: Array.from(output.raw, (v: number) =>
              v < 0 ? null : Boolean(v),
            ),
            confirmed: Array.from(output.confirmed, (v: number) =>
              v < 0 ? null : Boolean(v),
            ),
            summary: output.summary,
            profileId: output.profileId,
            sourceSummary: output.sourceSummary,
            version: output.sourceExecution!.version,
            numeric: Object.values(
              output.sourceExecution!.wireParameters,
            ).every((p) => typeof p.value === "number"),
          });
        }
        return { metadata, results };
      } finally {
        worker.terminate();
      }
    },
    { url, cases },
  );
  expect(evidence.metadata).toEqual(cards);
  for (const c of cases) {
    const actual = evidence.results.find(
      (r) => r.ruleId === c.ruleId && r.id === c.id,
    )!;
    expect(actual).toBeTruthy();
    for (const key of [
      "raw",
      "confirmed",
      "summary",
      "profileId",
      "sourceSummary",
    ] as const)
      expect(actual[key], `${c.ruleId}/${c.id}/${key}`).toEqual(
        c.expected[key],
      );
    expect(actual.version).toBe("oba-source-execution-v1");
    expect(actual.numeric).toBe(true);
  }
});

test("Source worker validates UTC lexical precision before floating clock conversion", async ({
  page,
}) => {
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("engine.worker")) url = worker.url();
  });
  await page.goto("/open-building-analytics-wg/#rules/openfdd.fc1");
  await expect(
    page.getByRole("region", { name: "Actual native Source execution" }),
  ).toBeVisible();
  const result = await page.evaluate(async (url) => {
    const worker = new Worker(url, { type: "module" });
    const tokens = [
      "2026-01-01T00:00:00.0000001Z",
      "2026-01-01T00:00:00.١Z",
      "2026-02-30T00:00:00Z",
      "2026-01-01T00:00:00+05:00",
    ];
    try {
      const errors: string[] = [];
      for (let i = 0; i < tokens.length; i++) {
        errors.push(
          await new Promise<string>((resolve) => {
            worker.onmessage = ({ data }) => resolve(data.error || "accepted");
            worker.postMessage({
              requestId: i,
              type: "run",
              ruleId: "openfdd.fc1",
              input: {
                timestamps: new Float64Array(),
                timestampsUtc: [tokens[i]],
                columns: {},
              },
              params: {},
            });
          }),
        );
      }
      return errors;
    } finally {
      worker.terminate();
    }
  }, url);
  expect(result).toHaveLength(4);
  for (const error of result) {
    expect(error).not.toBe("accepted");
    expect(error).not.toContain("column");
  }
});

test("Source bundled playground example preserves explicit overrides and native capture", async ({
  page,
}) => {
  const card = cards.find((c) => c.id === "openfdd.fc1");
  const witness = cases.find(
    (c) => c.ruleId === card.id && c.id === card.workedExample,
  )!;
  await page.goto("/open-building-analytics-wg/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await page.getByLabel("Bundled dataset").selectOption("openfdd.fc1");
  await page.getByRole("button", { name: "Load bundled sample" }).click();
  await expect(
    page.getByRole("combobox", { name: "Equipment type", exact: true }),
  ).toHaveValue("air-handling-unit");
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Run local screening" }).click();
  const evidence = page.getByRole("region", {
    name: "Actual native Source execution",
  });
  await expect(evidence).toBeVisible();
  for (const value of Object.values(witness.expected.sourceSummary))
    await expect(evidence).toContainText(value as string);
  await evidence
    .getByText("Actual effective wire parameters and literal text", {
      exact: true,
    })
    .click();
  await expect(evidence).toContainText(
    `Explicit canonical keys: ${Object.keys(witness.params).sort().join(", ") || "none"}`,
  );
  expect(requests).toEqual([]);
});

test("Source-only CSV playground retains frozen one-microsecond rows", async ({
  page,
}) => {
  const folder = resolve(
    root,
    "rules/openfdd/fc1/vectors/microsecond-intervals",
  );
  const card = cards.find((c) => c.id === "openfdd.fc1");
  await page.goto("/open-building-analytics-wg/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  await page
    .getByLabel("Local UTF-8 CSV")
    .setInputFiles(resolve(folder, "input.csv"));
  await page
    .getByRole("combobox", { name: "Equipment type", exact: true })
    .selectOption("air-handling-unit");
  await page
    .getByRole("combobox", { name: "Timestamp column", exact: true })
    .selectOption("timestamp_utc");
  await page
    .getByRole("combobox", { name: "Native rule", exact: true })
    .selectOption("openfdd.fc1");
  await page.getByRole("button", { name: "Add configuration" }).click();
  for (const role of [...card.roles.required, ...card.roles.optional])
    await page
      .getByRole("combobox", { name: `${role.name} column`, exact: true })
      .selectOption(role.name);
  await page.locator(".configuration").first().locator("summary").click();
  const parameter = card.parameters.find(
    (p: { name: string }) => p.name === "confirmationSeconds",
  );
  await page
    .getByLabel(`${parameter.label} (${parameter.unit})`, { exact: true })
    .fill("0");
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Run local screening" }).click();
  await expect(
    page.getByRole("region", { name: "Actual native Source execution" }),
  ).toBeVisible();
  const download = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download selected full CSV results" })
    .click();
  const stream = await (await download).createReadStream();
  const parts = [];
  for await (const chunk of stream!) parts.push(chunk);
  const rows = Buffer.concat(parts)
    .toString()
    .trim()
    .split("\r\n")
    .map((r) => r.split(","));
  expect(rows[0][1]).toBe("timestamp_utc_microseconds");
  expect(rows.slice(1).map((row) => row[1])).toEqual([
    "1767225600000000",
    "1767225600000001",
    "1767225600000002",
  ]);
});

test("Source playground preserves reserved numeric-looking equipment labels for native refusal", async ({
  page,
}) => {
  await page.goto("/open-building-analytics-wg/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  await page.getByLabel("Local UTF-8 CSV").setInputFiles({
    name: "equipment.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(
      "timestamp_utc,equipment_id,discharge_air_static_pressure,discharge_air_static_pressure_setpoint,supply_fan_speed_command\n2026-01-01T00:00:00Z,01,200,250,100\n2026-01-01T00:05:00Z,1,200,250,100\n",
    ),
  });
  await page
    .getByRole("combobox", { name: "Equipment type", exact: true })
    .selectOption("air-handling-unit");
  await page
    .getByRole("combobox", { name: "Timestamp column", exact: true })
    .selectOption("timestamp_utc");
  await page
    .getByRole("combobox", { name: "Native rule", exact: true })
    .selectOption("openfdd.fc1");
  await page.getByRole("button", { name: "Add configuration" }).click();
  for (const role of cards.find((c) => c.id === "openfdd.fc1").roles.required)
    await page
      .getByRole("combobox", { name: `${role.name} column`, exact: true })
      .selectOption(role.name);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Run local screening" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "invalid_input /columns/equipment_id",
  );
  await expect(
    page.getByRole("heading", { name: "Screening results" }),
  ).toHaveCount(0);
});
