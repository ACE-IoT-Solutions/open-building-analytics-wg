import { pythonDiagnostics } from "../python-diagnostics";
import { expect, test } from "@playwright/test";
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import type { Rule } from "../../src/lib/generated/cards";
const cards: Rule[] = readdirSync("src/data/generated")
  .filter((p) => p.startsWith("rule-"))
  .map((p): Rule => JSON.parse(readFileSync(`src/data/generated/${p}`, "utf8")))
  // This workload preserves the canonical 0.2 baseline; Source execution has its own admission.
  .filter(
    (card) =>
      card.specVersion === "0.2.0" &&
      !("profile" in card.pipeline) &&
      card.implementations.rust.status !== "not_implemented",
  );
expect(cards).toHaveLength(16);
const profiles = cards.map((c) => ({
  id: c.id,
  title: c.title,
  equipment: c.equipment,
  roles: c.roles.required,
  parameters: c.parameters,
}));
const workerPath = `/assets/${readdirSync("dist/assets").find((p) => /^playground\.worker-.*\.js$/.test(p))!}`;
let diagnostics: ReturnType<typeof pythonDiagnostics>;
test.beforeAll(() => {
  diagnostics = [
    ...pythonDiagnostics("g36.mzvav.*"),
    ...pythonDiagnostics("oba.sensor.flatline"),
  ];
});
test("992 nonempty literal cases preserve native outcomes/diagnostics via CSV; 13 empty datasets fail closed", async ({
  page,
}) => {
  await page.goto("/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  const result = await page.evaluate(
    async ({ workerPath, profiles, cards, diagnostics }) => {
      const worker = new Worker(workerPath, { type: "module" });
      let sequence = 0;
      const pending = new Map<
        number,
        { resolve: (value: unknown) => void; reject: (e: Error) => void }
      >();
      worker.onmessage = ({ data }) => {
        const p = pending.get(data.requestId)!;
        pending.delete(data.requestId);
        if (data.error) p.reject(new Error(data.error));
        else p.resolve(data.result);
      };
      const request = (type: string, payload: unknown): Promise<unknown> =>
        new Promise((resolve, reject) => {
          const requestId = ++sequence;
          pending.set(requestId, { resolve, reject });
          worker.postMessage({ requestId, type, payload });
        });
      const passed: string[] = [],
        emptyRefused: string[] = [],
        errors: string[] = [];
      await request("boot", { profiles });
      for (const card of cards)
        for (const vector of card.vectors) {
          const id = `${card.id}/${vector.case.id}`;
          if (!vector.input.length) {
            try {
              await request("load", {
                bytes: new TextEncoder().encode(
                  [
                    "timestamp_utc",
                    ...card.roles.required.map((r) => r.name),
                  ].join(",") + "\n",
                ).buffer,
                label: id,
              });
              errors.push(`${id} accepted empty CSV`);
            } catch (error) {
              if ((error as Error).message.includes("no observations"))
                emptyRefused.push(id);
              else
                errors.push(
                  `${id} unexpected error: ${(error as Error).message}`,
                );
            }
            continue;
          }
          const headers = Object.keys(vector.input[0]);
          const csv = [
            headers.join(","),
            ...vector.input.map((r) => headers.map((h) => r[h]).join(",")),
          ].join("\n");
          await request("load", {
            bytes: new TextEncoder().encode(csv).buffer,
            label: id,
          });
          const mapping = {
            version: 1,
            equipment: card.equipment[0],
            timestamp: { column: "timestamp_utc", format: "iso" },
            roles: Object.fromEntries(
              card.roles.required.map((r) => [
                r.name,
                { column: r.name, unit: r.unit },
              ]),
            ),
          };
          const params = Object.fromEntries(
            card.parameters.map((p) => [
              p.name,
              vector.case.params[p.name] ?? p.default,
            ]),
          );
          const evaluated = (await request("assess", {
            mapping,
            jobs: [{ id: "test", ruleId: card.id, params }],
          })) as { results: { summary: Record<string, unknown> }[] };
          const summary = evaluated.results[0].summary,
            expected = vector.expected;
          const tolerance = vector.case.tolerance.absoluteSeconds;
          for (const [key, value] of Object.entries(expected.summary))
            if (
              typeof value === "number"
                ? !Number.isFinite(summary[key]) ||
                  Math.abs((summary[key] as number) - value) > tolerance
                : summary[key] !== value
            )
              errors.push(`${id} summary ${key}`);
          const chunks = (await request("export", {
            id: "test",
          })) as ArrayBuffer[];
          const rows = new TextDecoder()
            .decode(new Uint8Array(await new Blob(chunks).arrayBuffer()))
            .trimEnd()
            .split("\r\n")
            .map((r) => r.split(","));
          const names = rows.shift()!,
            diag = diagnostics.find(
              (d) => d.ruleId === card.id && d.caseId === vector.case.id,
            )?.diagnostics;
          if (!diag)
            throw new Error(`Missing independent Python diagnostics ${id}`);
          if (rows.length !== expected.raw.length)
            errors.push(`${id} row count`);
          for (let i = 0; i < rows.length; i++) {
            const row = rows[i],
              convert = (v: boolean | null) => (v === null ? "" : String(v));
            if (
              row[3] !== convert(expected.raw[i]) ||
              row[4] !== convert(expected.confirmed[i])
            )
              errors.push(`${id} native booleans row ${i}`);
            for (const [name, values] of Object.entries(diag)) {
              const text = row[names.indexOf(name)],
                want = values[i];
              if (want === null ? text !== "" : Number(text) !== want)
                errors.push(`${id} diagnostic ${name} row ${i}`);
            }
          }
          passed.push(id);
        }
      worker.terminate();
      return { passed, emptyRefused, errors };
    },
    { workerPath, profiles, cards, diagnostics },
  );
  mkdirSync("test-results/playground-transport", { recursive: true });
  writeFileSync(
    "test-results/playground-transport/1005.json",
    JSON.stringify(result, null, 2) + "\n",
  );
  expect(result.errors).toEqual([]);
  expect(result.passed).toHaveLength(992);
  expect(result.emptyRefused).toHaveLength(13);
});
test("actual worker refuses missing evidence, wrong units, nonincreasing or ambiguous clocks; unknown text is not proof", async ({
  page,
}) => {
  await page.goto("/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
  const result = await page.evaluate(
    async ({ workerPath, profiles }) => {
      const worker = new Worker(workerPath, { type: "module" });
      let id = 0;
      const rpc = (type: string, payload: unknown) =>
        new Promise<unknown>((resolve, reject) => {
          const requestId = ++id;
          worker.onmessage = ({ data }) =>
            data.error ? reject(new Error(data.error)) : resolve(data.result);
          worker.postMessage({ requestId, type, payload });
        });
      const profile = profiles.find((p) => p.id === "g36.mzvav.fc01")!;
      await rpc("boot", { profiles });
      const mapping = {
        version: 1,
        equipment: profile.equipment[0],
        timestamp: { column: "ts", format: "iso" },
        roles: Object.fromEntries(
          profile.roles.map((r) => [r.name, { column: r.name, unit: r.unit }]),
        ),
      };
      const params = Object.fromEntries(
        profile.parameters.map((p) => [p.name, p.default]),
      );
      params.smoothingSeconds = 0;
      params.confirmationSeconds = 0;
      const jobs = [{ id: "test", ruleId: profile.id, params }];
      const headers = ["ts", ...profile.roles.map((r) => r.name)];
      const load = async (t: string[], proof = "1") =>
        rpc("load", {
          bytes: new TextEncoder().encode(
            [
              headers.join(","),
              ...t.map((time) => `${time},100,250,100,${proof},0`),
            ].join("\n"),
          ).buffer,
          label: "test",
        });
      const failures: string[] = [];
      for (const timestamps of [
        ["2026-01-01T00:00:00Z", "2026-01-01T00:00:00Z"],
        ["2026-01-01T00:01:00Z", "2026-01-01T00:00:00Z"],
        ["2026-01-01 00:00:00", "2026-01-01 00:01:00"],
      ]) {
        await load(timestamps);
        try {
          await rpc("assess", { mapping, jobs });
          failures.push("clock accepted");
        } catch {
          /* expected refusal */
        }
      }
      await load(["2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"]);
      const missing = structuredClone(mapping);
      delete (missing.roles as Record<string, unknown>)
        .zone_group_mode_last_changed_at;
      for (const candidate of [
        missing,
        {
          ...mapping,
          roles: {
            ...mapping.roles,
            discharge_air_static_pressure: {
              column: "discharge_air_static_pressure",
              unit: "°F",
            },
          },
        },
      ])
        try {
          await rpc("assess", { mapping: candidate, jobs });
          failures.push("missing/units accepted");
        } catch {
          /* expected refusal */
        }
      await load(["2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"], "true");
      const value = (await rpc("assess", { mapping, jobs })) as {
        results: { summary: { status: string } }[];
      };
      worker.terminate();
      return { failures, status: value.results[0].summary.status };
    },
    { workerPath, profiles },
  );
  expect(result.failures).toEqual([]);
  expect(result.status).toBe("not_assessed");
});
