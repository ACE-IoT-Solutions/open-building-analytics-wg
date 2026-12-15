import { expect, test } from "@playwright/test";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { exampleFrame, exactJson } from "../src/lib/aircx/transport";
const conditionId = "aircx.hw.low-water-delta-t";
const folder = "../rules/aircx/hw.low-water-delta-t";
const card = JSON.parse(readFileSync(`${folder}/card.yaml`, "utf8"));
const literal = JSON.parse(
  readFileSync(`${folder}/vectors/${card.workedExample}/case.json`, "utf8"),
);
const frame = exampleFrame(literal.input);
const values = frame.rows[0].values;
const quote = (v: unknown) => `"${String(v ?? "").replaceAll('"', '""')}"`;
const row = frame.columns.map((name) => quote(values[name])).join(",");
const csv = Buffer.from(
  [
    ["clock", ...frame.columns].map(quote).join(","),
    ...Array.from(
      { length: 100_000 },
      (_, i) => `${BigInt(i) * 300_000_000n},${row}`,
    ),
  ].join("\n"),
);

test("100000 qualified CSV rows retain native completed-window output and responsive bounded UI", async ({
  page,
}) => {
  test.setTimeout(180_000);
  await page.goto(`./#rules/${conditionId}`);
  await expect(
    page.getByRole("button", { name: "Evaluate native C6", exact: true }),
  ).toBeEnabled();
  await page
    .getByRole("combobox", { name: "Input source", exact: true })
    .selectOption("csv");
  const binding = page.getByRole("textbox", {
    name: "Explicit C6 binding JSON",
    exact: true,
  });
  await binding.fill(exactJson(literal.binding));
  await page
    .getByRole("textbox", {
      name: "Canonical SI parameter overrides JSON",
      exact: true,
    })
    .fill(exactJson(literal.parameters));
  await page
    .getByRole("textbox", { name: "CSV clock column", exact: true })
    .fill("clock");
  await page
    .getByRole("combobox", { name: "CSV clock representation", exact: true })
    .selectOption("micros");
  const requests: string[] = [];
  page.on("request", (r) => {
    if (!/^(blob|data):/.test(r.url())) requests.push(r.url());
  });
  const start = Date.now();
  await page
    .getByLabel("Local CSV", { exact: true })
    .setInputFiles({
      name: "100000-c6.csv",
      mimeType: "text/csv",
      buffer: csv,
    });
  await page
    .getByRole("button", { name: "Evaluate native C6", exact: true })
    .click();
  const responseStart = Date.now();
  await binding.focus();
  await binding.press("End");
  await expect(binding).toBeFocused();
  const responseMs = Date.now() - responseStart;
  await expect(
    page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    }),
  ).toBeVisible({ timeout: 60_000 });
  const evaluateWallMs = Date.now() - start;
  await expect(
    page.getByRole("region", {
      name: "Actual native completed-window result",
      exact: true,
    }),
  ).toContainText("100000 original observations");
  await page
    .getByRole("combobox", { name: "Native result collection", exact: true })
    .selectOption("observationEligibility");
  await page
    .getByRole("spinbutton", { name: "Native record index", exact: true })
    .fill("99999");
  const record = page.getByRole("region", {
    name: "Selected native C6 record",
    exact: true,
  });
  await expect(record).toContainText('"timestampMicros": "29999700000000"');
  expect((await record.innerText()).length).toBeLessThan(20_000);
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page
      .getByRole("button", { name: "Export native C6 snapshot", exact: true })
      .click(),
  ]);
  const bytes = readFileSync((await download.path())!, "utf8");
  const snapshot = JSON.parse(bytes),
    native = snapshot.result;
  expect(Object.keys(native)).toHaveLength(10);
  expect(native.inputCount).toBe(100_000);
  expect(native.observationEligibility).toHaveLength(100_000);
  expect(native.completedRecords.length).toBeGreaterThan(0);
  expect(native.observationEligibility[0].timestampMicros).toBe("0");
  expect(native.observationEligibility[99_999].timestampMicros).toBe(
    "29999700000000",
  );
  expect(native).not.toHaveProperty("raw");
  expect(native).not.toHaveProperty("summary");
  expect(requests).toEqual([]);
  expect(responseMs).toBeLessThan(250);
  expect(evaluateWallMs).toBeLessThan(60_000);
  mkdirSync("test-results/aircx-capacity", { recursive: true });
  writeFileSync(
    "test-results/aircx-capacity/100000.json",
    JSON.stringify(
      {
        rows: 100000,
        conditionId,
        evaluateWallMs,
        responseMs,
        noNetworkAfterIngress: requests,
        completedRecords: native.completedRecords.length,
        exportedObservations: native.observationEligibility.length,
        exportBytes: bytes.length,
      },
      null,
      2,
    ) + "\n",
  );
});
