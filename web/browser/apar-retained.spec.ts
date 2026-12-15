import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
const definition = JSON.parse(
  readFileSync(resolve("../rules/apar/r25/vectors/fault/case.json"), "utf8"),
);

test("retained APAR sessions run current parameters and reject invalidated or foreign tokens", async ({
  page,
}) => {
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("engine.worker")) url = worker.url();
  });
  await page.goto("/#rules/apar.r25");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  const evidence = await page.evaluate(
    async ({ url, params, binding }) => {
      const worker = new Worker(url, { type: "module" });
      const other = new Worker(url, { type: "module" });
      let next = 0;
      const input = {
        timestamps: new Float64Array(),
        timestampsUtc: ["2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"],
        equipmentIds: ["AHU-APAR", "AHU-APAR"],
        columns: {
          ahu_occupied_operation_status: new Float64Array([1, 1]),
          apar_operating_mode: new Float64Array([1, 1]),
          discharge_air_temperature: new Float64Array([23, 23]),
          discharge_air_temperature_setpoint: new Float64Array([20, 20]),
        },
      };
      type Reply = {
        error?: string;
        errorCode?: string;
        inputToken?: string;
        raw?: number[];
      };
      const call = (target: Worker, payload: Record<string, unknown>) =>
        new Promise<Reply>((resolve) => {
          target.onmessage = ({ data }) =>
            resolve({
              error: data.error,
              errorCode: data.errorCode,
              inputToken: data.inputToken,
              raw: data.result ? Array.from(data.result.raw) : undefined,
            });
          target.postMessage({
            requestId: ++next,
            ruleId: "apar.r25",
            params,
            aparBinding: binding,
            ...payload,
          });
        });
      try {
        const full = await call(worker, { type: "run", input });
        const retained = await call(worker, {
          type: "run-retained",
          inputToken: full.inputToken,
          params: { ...params, temperatureAllowance: 4 },
        });
        const foreignSession = await call(other, {
          type: "run-retained",
          inputToken: full.inputToken,
        });
        const malformed = await call(worker, {
          type: "run",
          input: {
            ...input,
            timestampsUtc: [
              input.timestampsUtc[0],
              "2026-01-01T00:01:00.000000100Z",
            ],
          },
        });
        const stale = await call(worker, {
          type: "run-retained",
          inputToken: full.inputToken,
        });
        const replacement = await call(worker, { type: "run", input });
        const missing = await call(worker, { type: "run" });
        const missingStale = await call(worker, {
          type: "run-retained",
          inputToken: replacement.inputToken,
        });
        const unavailable = await call(worker, {
          type: "run-retained",
          ruleId: "g36.fcu.fc01",
          inputToken: "invalid",
          params: { bad: true },
        });
        return {
          full,
          retained,
          foreignSession,
          malformed,
          stale,
          replacement,
          missing,
          missingStale,
          unavailable,
        };
      } finally {
        worker.terminate();
        other.terminate();
      }
    },
    { url, params: definition.params, binding: definition.aparBinding },
  );
  expect(evidence.full.raw).toEqual([1, 1]);
  expect(evidence.retained.raw).toEqual([0, 0]);
  expect(evidence.retained.inputToken).toBe(evidence.full.inputToken);
  expect(evidence.foreignSession.errorCode).toBe("stale_apar_input");
  expect(evidence.malformed.error).toContain("invalid_timestamp");
  expect(evidence.stale.errorCode).toBe("stale_apar_input");
  expect(evidence.replacement.raw).toEqual(evidence.full.raw);
  expect(evidence.replacement.inputToken).not.toBe(evidence.full.inputToken);
  expect(evidence.missing.error).toContain("Run needs");
  expect(evidence.missingStale.errorCode).toBe("stale_apar_input");
  expect(evidence.unavailable.error).toContain("not_implemented");
  expect(evidence.unavailable.errorCode).toBeUndefined();
});
