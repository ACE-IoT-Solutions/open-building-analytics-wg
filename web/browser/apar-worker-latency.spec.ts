import { test, expect } from "@playwright/test";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
const root = resolve(".."),
  fixtures = readdirSync(resolve(root, "rules/apar"))
    .sort()
    .map((id) => {
      const directory = resolve(root, "rules/apar", id, "vectors/fault");
      const definition = JSON.parse(
        readFileSync(resolve(directory, "case.json"), "utf8"),
      );
      const [headers, row] = readFileSync(
        resolve(directory, "input.csv"),
        "utf8",
      )
        .split(/\r?\n/)
        .map((line) => line.split(","));
      return {
        ruleId: `apar.${id}`,
        params: definition.params,
        binding: definition.aparBinding,
        columns: Object.fromEntries(
          headers
            .slice(1)
            .filter((name) => name !== "equipment_id")
            .map((name) => [name, Number(row[headers.indexOf(name)])]),
        ),
      };
    });

test("all28 APAR workers meet the unchanged5ms warm2000-sample budget", async ({
  page,
}, testInfo) => {
  test.setTimeout(120000);
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("engine.worker")) url = worker.url();
  });
  await page.goto("/#rules/apar.r25");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  const evidence = await page.evaluate(
    async ({ url, fixtures }) => {
      const worker = new Worker(url, { type: "module" });
      let next = 0;
      const pending = new Map<
        number,
        {
          resolve: (v: {
            result: {
              raw: Int8Array;
              confirmed: Int8Array;
              timeline: {
                timestamps: Float64Array;
                raw: Int8Array;
                confirmed: Int8Array;
              };
            };
            inputToken?: string;
          }) => void;
          reject: (e: Error) => void;
        }
      >();
      worker.onmessage = ({ data }) => {
        const p = pending.get(data.requestId)!;
        pending.delete(data.requestId);
        if (data.error) p.reject(new Error(data.error));
        else p.resolve(data);
      };
      const request = (payload: Record<string, unknown>) =>
        new Promise<{
          result: {
            raw: Int8Array;
            confirmed: Int8Array;
            timeline: {
              timestamps: Float64Array;
              raw: Int8Array;
              confirmed: Int8Array;
            };
          };
          inputToken?: string;
        }>((resolve, reject) => {
          const requestId = ++next;
          pending.set(requestId, { resolve, reject });
          worker.postMessage({ ...payload, requestId });
        });
      const timestampsUtc = Array.from({ length: 2000 }, (_, row) =>
        new Date(1767225600000 + row * 60000).toISOString(),
      );
      const measured = [];
      try {
        for (const fixture of fixtures) {
          const input = {
            timestamps: new Float64Array(),
            timestampsUtc,
            equipmentIds: Array.from(
              { length: 2000 },
              () => fixture.binding.equipmentId,
            ),
            columns: Object.fromEntries(
              Object.entries(fixture.columns).map(([key, value]) => [
                key,
                new Float64Array(2000).fill(value),
              ]),
            ),
          };
          const samples = [];
          let inputToken: string | undefined;
          for (let iteration = 0; iteration < 30; iteration++) {
            const started = performance.now();
            // Match Engine.run: first warmup admits the dataset; every later
            // request runs the same full native batch with current parameters.
            const reply = await request({
              ...(inputToken
                ? { type: "run-retained", inputToken }
                : { type: "run", input }),
              ruleId: fixture.ruleId,
              params: fixture.params,
              aparBinding: fixture.binding,
            });
            const output = reply.result;
            if (!reply.inputToken)
              throw new Error("Native input token missing");
            inputToken = reply.inputToken;
            const ms = performance.now() - started;
            if (
              [
                output.raw,
                output.confirmed,
                ...Object.values(output.timeline),
              ].some((values) => values.length !== 2000)
            )
              throw new Error("Incomplete native output");
            if (iteration >= 5) samples.push(ms);
          }
          const sorted = [...samples].sort((a, b) => a - b);
          measured.push({
            ruleId: fixture.ruleId,
            samples,
            median: sorted[12],
            p95: sorted[23],
            warmups: 5,
            timed: 25,
            fullInputRequests: 1,
            retainedInputRequests: 29,
            nativeFullBatchEvaluations: 30,
          });
        }
        return measured;
      } finally {
        worker.terminate();
      }
    },
    { url, fixtures },
  );
  const path = testInfo.outputPath("apar-worker-latency.json");
  writeFileSync(path, JSON.stringify(evidence, null, 2));
  await testInfo.attach("apar-worker-latency.json", {
    path,
    contentType: "application/json",
  });
  expect(evidence).toHaveLength(28);
  for (const row of evidence) {
    expect(row.samples).toHaveLength(25);
    expect(row.p95, row.ruleId).toBeLessThan(5);
  }
  console.log(
    `APAR28 warm2000-sample maximum p95 ${Math.max(...evidence.map((row) => row.p95)).toFixed(2)}ms /5ms`,
  );
});
