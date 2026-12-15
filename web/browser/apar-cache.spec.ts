import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const definition = JSON.parse(
  readFileSync(resolve("../rules/apar/r25/vectors/fault/case.json"), "utf8"),
);

test("APAR transport reuse evaluates fresh parameters and rejects changed clocks, identities and containers", async ({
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
      let next = 0;
      const input = {
        timestamps: new Float64Array(),
        timestampsUtc: [
          "2026-01-01T00:00:00Z",
          "2026-01-01T00:01:00Z",
          "2026-01-01T00:02:00Z",
        ],
        equipmentIds: ["AHU-APAR", "AHU-APAR", "AHU-APAR"],
        columns: {
          ahu_occupied_operation_status: new Float64Array([1, 1, 1]),
          apar_operating_mode: new Float64Array([1, 1, 1]),
          discharge_air_temperature: new Float64Array([23, 23, 23]),
          discharge_air_temperature_setpoint: new Float64Array([20, 20, 20]),
        },
      };
      const call = (overrides: Record<string, unknown> = {}) =>
        new Promise<{ error?: string; raw?: number[]; faultSeconds?: number }>(
          (resolve, reject) => {
            const timeout = setTimeout(
              () => reject(new Error("Native worker did not reply")),
              5000,
            );
            worker.onmessage = ({ data }) => {
              clearTimeout(timeout);
              resolve(
                data.error
                  ? { error: data.error }
                  : {
                      raw: Array.from(data.result.raw),
                      faultSeconds: data.result.summary.faultSeconds,
                    },
              );
            };
            worker.postMessage({
              requestId: ++next,
              type: "run",
              ruleId: "apar.r25",
              input,
              params,
              aparBinding: binding,
              ...overrides,
            });
          },
        );
      try {
        const initial = await call();
        const threshold = await call({
          params: { ...params, temperatureAllowance: 4 },
        });
        input.columns.discharge_air_temperature.fill(20);
        const edited = await call();
        input.columns.discharge_air_temperature.fill(23);
        const restored = await call();
        const wrongContainer = await call({
          input: {
            ...input,
            columns: {
              ...input.columns,
              discharge_air_temperature: new Float32Array([23, 23, 23]),
            },
          },
        });
        const wrongIdentity = await call({
          input: { ...input, equipmentIds: ["OTHER", "AHU-APAR", "AHU-APAR"] },
        });
        const wrongBinding = await call({
          aparBinding: { ...binding, equipmentId: "OTHER" },
        });
        const invalidParameter = await call({
          params: { ...params, temperatureAllowance: true },
        });
        const collidingClock = await call({
          input: {
            ...input,
            timestampsUtc: [
              input.timestampsUtc[0],
              "2026-01-01T00:01:00.000000100Z",
              input.timestampsUtc[2],
            ],
          },
        });
        const final = await call();
        return {
          initial,
          threshold,
          edited,
          restored,
          wrongContainer,
          wrongIdentity,
          wrongBinding,
          invalidParameter,
          collidingClock,
          final,
        };
      } finally {
        worker.terminate();
      }
    },
    { url, params: definition.params, binding: definition.aparBinding },
  );
  expect(evidence.initial).toEqual({ raw: [1, 1, 1], faultSeconds: 120 });
  expect(evidence.threshold).toEqual({ raw: [0, 0, 0], faultSeconds: 0 });
  expect(evidence.edited).toEqual(evidence.threshold);
  expect(evidence.restored).toEqual(evidence.initial);
  expect(evidence.wrongContainer.error).toContain("Float64Array");
  expect(evidence.wrongIdentity.error).toBeTruthy();
  expect(evidence.wrongBinding.error).toBeTruthy();
  expect(evidence.invalidParameter.error).toContain("temperatureAllowance");
  expect(evidence.collidingClock.error).toContain(
    "invalid_timestamp at /rows/1/timestamp",
  );
  expect(evidence.collidingClock.error).toContain("cadence classification");
  expect(evidence.final).toEqual(evidence.initial);
});
