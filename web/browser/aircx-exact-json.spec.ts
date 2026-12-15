import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { csvFrame, exactJson } from "../src/lib/aircx/transport";
test("edits during boot retain readiness and native signed-zero export bits", async ({
  page,
}) => {
  let release!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/*.wasm", async (route) => {
    await gate;
    await route.continue();
  });
  let workerUrl = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("aircx.worker")) workerUrl = worker.url();
  });
  const conditionId = "aircx.air.high-duct-pressure";
  await page.goto(`./#rules/${conditionId}`);
  await page
    .getByRole("textbox", {
      name: "Canonical SI parameter overrides JSON",
      exact: true,
    })
    .fill('{"highPressureDamperThreshold":-0.0}');
  release();
  const evaluate = page.getByRole("button", {
    name: "Evaluate native C6",
    exact: true,
  });
  await expect(evaluate).toBeEnabled();
  await evaluate.click();
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page
      .getByRole("button", { name: "Export native C6 snapshot", exact: true })
      .click(),
  ]);
  const bytes = readFileSync((await download.path())!, "utf8");
  const snapshot = JSON.parse(bytes);
  expect(snapshot.requestJson).toContain('"highPressureDamperThreshold":-0.0');
  expect(JSON.stringify(snapshot.result.parameterEvidence)).toContain(
    "-0x0.0p+0",
  );
  expect(
    Object.values(
      snapshot.result.parameterEvidence.highPressureDamperThreshold,
    ).some((value) => Object.is(value, -0)),
  ).toBe(true);
  const transport = csvFrame(
    new TextEncoder().encode("clock,id,x\n1767225600000001,01,-0\n").buffer,
    "clock",
    "micros",
    "id",
  );
  const frame = JSON.parse(transport.json);
  expect(Object.is(frame.rows[0].values.x, -0)).toBe(true);
  expect(exactJson(frame)).toContain('"x":-0.0');
  expect(frame.rows[0].epochMicroseconds).toBe("1767225600000001");
  expect(frame.rows[0].values.id).toBe("01");
  const raw = await page.evaluate(
    async ({ url, conditionId, requestJson }) => {
      const worker = new Worker(url, { type: "module" });
      const call = (value: object) =>
        new Promise<{ result: { token: string; resultJson: string } }>(
          (resolve) => {
            worker.onmessage = ({ data }) => resolve(data);
            worker.postMessage(value);
          },
        );
      try {
        const run = await call({
          id: 1,
          type: "evaluate",
          conditionId,
          requestJson,
        });
        const result = await call({
          id: 2,
          type: "export",
          token: run.result.token,
        });
        return result.result.resultJson;
      } finally {
        worker.terminate();
      }
    },
    { url: workerUrl, conditionId, requestJson: snapshot.requestJson },
  );
  expect(bytes.endsWith(`,"result":${raw}}`)).toBe(true);
});
