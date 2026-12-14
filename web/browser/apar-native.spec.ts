import { test, expect } from "@playwright/test";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
const root = resolve(".."),
  cases = readdirSync(resolve(root, "rules/apar"))
    .sort()
    .flatMap((folder) =>
      readdirSync(resolve(root, "rules/apar", folder, "vectors"))
        .sort()
        .map((id) => {
          const path = resolve(root, "rules/apar", folder, "vectors", id),
            definition = JSON.parse(
              readFileSync(resolve(path, "case.json"), "utf8"),
            );
          const [headers, ...rows] = readFileSync(
            resolve(path, "input.csv"),
            "utf8",
          )
            .trim()
            .split(/\r?\n/)
            .map((line) => line.split(","));
          return {
            ruleId: `apar.${folder}`,
            caseId: definition.id,
            params: definition.params,
            binding: definition.aparBinding,
            times: rows.map((row) => row[0]),
            labels: headers.includes("equipment_id")
              ? rows.map((row) => row[headers.indexOf("equipment_id")])
              : undefined,
            columns: Object.fromEntries(
              headers
                .slice(1)
                .filter((name) => name !== "equipment_id")
                .map((name) => [
                  name,
                  rows.map((row) =>
                    row[headers.indexOf(name)] === ""
                      ? null
                      : Number(row[headers.indexOf(name)]),
                  ),
                ]),
            ),
            expected: JSON.parse(
              readFileSync(resolve(path, "expected.json"), "utf8"),
            ),
          };
        }),
    );
const observations = JSON.parse(
  readFileSync(
    resolve(root, "docs/evidence/apar-rust-candidate/rust-observed.json"),
    "utf8",
  ),
);

test("actual APAR worker passes351 independent cases and all five frozen Rust observations", async ({
  page,
}) => {
  test.setTimeout(120000);
  expect(cases).toHaveLength(351);
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("engine.worker")) url = worker.url();
  });
  await page.goto("/#rules/apar.r01");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  expect(url).not.toBe("");
  const results = await page.evaluate(
    async ({ url, cases }) => {
      const worker = new Worker(url, { type: "module" });
      let next = 0;
      const pending = new Map<
        number,
        { resolve: (v: unknown) => void; reject: (e: Error) => void }
      >();
      worker.onmessage = ({ data }) => {
        const p = pending.get(data.requestId)!;
        pending.delete(data.requestId);
        if (data.error) p.reject(new Error(data.error));
        else p.resolve(data.result);
      };
      const request = (payload: Record<string, unknown>) =>
        new Promise<unknown>((resolve, reject) => {
          const requestId = ++next;
          pending.set(requestId, { resolve, reject });
          worker.postMessage({ ...payload, requestId });
        });
      try {
        const result = [];
        for (const c of cases) {
          const output = (await request({
            type: "run",
            ruleId: c.ruleId,
            params: c.params,
            aparBinding: c.binding,
            input: {
              timestamps: new Float64Array(),
              timestampsUtc: c.times,
              equipmentIds: c.labels,
              columns: Object.fromEntries(
                Object.entries(c.columns).map(([key, values]) => [
                  key,
                  Float64Array.from(
                    values as (number | null)[],
                    (v) => v ?? NaN,
                  ),
                ]),
              ),
            },
          })) as import("../src/lib/runtime").RuleOutput;
          const states = (values: Int8Array) =>
            Array.from(values, (v) => (v < 0 ? null : Boolean(v)));
          result.push({
            ruleId: c.ruleId,
            caseId: c.caseId,
            output: {
              raw: states(output.raw),
              confirmed: states(output.confirmed),
              summary: output.summary,
              diagnostics: Object.fromEntries(
                Object.entries(output.diagnostics).map(([key, values]) => [
                  key,
                  Array.from(values, (v) => (Number.isFinite(v) ? v : null)),
                ]),
              ),
              timeline: {
                timestamps: Array.from(output.timeline.timestamps),
                raw: states(output.timeline.raw),
                confirmed: states(output.timeline.confirmed),
              },
            },
          });
        }
        return result;
      } finally {
        worker.terminate();
      }
    },
    { url, cases },
  );
  for (const c of cases) {
    const actual = results.find(
      (row) => row.ruleId === c.ruleId && row.caseId === c.caseId,
    )!.output;
    for (const key of ["raw", "confirmed", "summary"] as const)
      expect(actual[key], `${c.ruleId}/${c.caseId}/${key}`).toEqual(
        c.expected[key],
      );
    const observed = observations.find(
      (row: { ruleId: string; caseId: string }) =>
        row.ruleId === c.ruleId && row.caseId === c.caseId,
    );
    expect(
      actual,
      `${c.ruleId}/${c.caseId}/five-field observed parity`,
    ).toEqual(observed.output);
  }
});

test("APAR example keeps binding requirements and exact cadence gaps visible", async ({
  page,
}) => {
  await page.goto("/#rules/apar.r04");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  await page
    .getByText("Qualified APAR example binding", { exact: true })
    .click();
  await expect(
    page.locator("details").filter({
      has: page.getByText("Qualified APAR example binding", { exact: true }),
    }),
  ).toContainText("oba-apar-context-v1");
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption("gap");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  await expect(page.getByRole("alert")).toHaveCount(0);
});

test("APAR CSV derived context maps qualified commands and refuses a manufactured clock link", async ({
  page,
}) => {
  const card = JSON.parse(
    readFileSync(resolve(root, "rules/apar/r04/card.yaml"), "utf8"),
  );
  const fixture = cases.find(
    (c) => c.ruleId === "apar.r04" && c.caseId === "fault",
  )!;
  const binding = structuredClone(fixture.binding);
  binding.mode = {
    kind: "derived",
    heatingColumn: "heating_valve_position_command",
    coolingColumn: "cooling_valve_position_command",
    mixingColumn: "outdoor_air_intake_damper_position_command",
    minimumMixingCommand: { constant: 0 },
  };
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("playground.worker")) url = worker.url();
  });
  await page.goto("/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  const result = await page.evaluate(
    async ({ url, card, fixture, binding }) => {
      const worker = new Worker(url, { type: "module" });
      let next = 0;
      const pending = new Map<
        number,
        { resolve: (v: unknown) => void; reject: (e: Error) => void }
      >();
      worker.onmessage = ({ data }) => {
        const call = pending.get(data.requestId)!;
        pending.delete(data.requestId);
        if (data.error) call.reject(new Error(data.error));
        else call.resolve(data.result);
      };
      const request = (type: string, payload: unknown) =>
        new Promise<unknown>((resolve, reject) => {
          const requestId = ++next;
          pending.set(requestId, { resolve, reject });
          worker.postMessage({ type, payload, requestId });
        });
      const columns = [
        "ahu_occupied_operation_status",
        "heating_valve_position_command",
        "cooling_valve_position_command",
        "outdoor_air_intake_damper_position_command",
      ];
      const mapping = {
        version: 1,
        equipment: card.equipment[0],
        timestamp: { column: "timestamp_utc", format: "iso" },
        roles: Object.fromEntries(
          columns.map((name) => [
            name,
            {
              column: name,
              unit: name === "ahu_occupied_operation_status" ? "1" : "%",
            },
          ]),
        ),
      };
      const jobs = [
        {
          id: "derived",
          ruleId: card.id,
          params: Object.fromEntries(
            card.parameters.map((p: { name: string; default: number }) => [
              p.name,
              fixture.params[p.name] ?? p.default,
            ]),
          ),
          aparBindingText: JSON.stringify(binding),
        },
      ];
      const text = (last: string) =>
        [
          "timestamp_utc,equipment_id," + columns.join(","),
          "2026-01-01T00:00:00Z,AHU-APAR,1,100,0,0",
          `${last},AHU-APAR,1,100,0,0`,
        ].join("\n");
      try {
        await request("boot", {
          profiles: [
            {
              id: card.id,
              title: card.title,
              equipment: card.equipment,
              aparPolicyId: card.pipeline.apar.policyId,
              roles: card.roles.required,
              parameters: card.parameters,
            },
          ],
        });
        await request("load", {
          bytes: new TextEncoder().encode(text("2026-01-01T00:01:00Z")).buffer,
          label: "derived",
        });
        const evaluated = await request("assess", { mapping, jobs });
        await request("load", {
          bytes: new TextEncoder().encode(text("2026-01-01T00:01:00.0000001Z"))
            .buffer,
          label: "precision",
        });
        let error = "";
        try {
          await request("assess", { mapping, jobs });
        } catch (e) {
          error = String(e);
        }
        return { evaluated, error };
      } finally {
        worker.terminate();
      }
    },
    { url, card, fixture, binding },
  );
  expect(
    (result.evaluated as { results: { summary: { faultSeconds: number } }[] })
      .results[0].summary.faultSeconds,
  ).toBe(60);
  expect(result.error).toContain("/rows/1/timestamp");
});

test("APAR CSV example exports its explicit binding and original UTC text locally", async ({
  page,
}) => {
  await page.goto("/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  const requests: string[] = [];
  page.on("request", (r) => requests.push(r.url()));
  await page.getByLabel("Bundled dataset").selectOption("apar.r04");
  await page.getByRole("button", { name: "Load bundled sample" }).click();
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Run local screening" }).click();
  await expect(
    page.getByRole("heading", { name: "Screening results" }),
  ).toBeVisible();
  const mapping = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download mapping JSON" }).click();
  const stream = await (await mapping).createReadStream(),
    parts = [];
  for await (const chunk of stream!) parts.push(chunk);
  const exported = JSON.parse(Buffer.concat(parts).toString());
  expect(JSON.parse(exported.jobs[0].aparBindingText).classifierId).toBe(
    "oba-apar-context-v1",
  );
  const download = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download selected full CSV results" })
    .click();
  const csv = await (await download).createReadStream(),
    chunks = [];
  for await (const chunk of csv!) chunks.push(chunk);
  const text = Buffer.concat(chunks).toString();
  expect(text).toContain(
    "timestamp_unix_seconds,timestamp_utc_original,job,rule,raw,confirmed",
  );
  expect(text).toContain("2026-");
  expect(requests).toEqual([]);
});
