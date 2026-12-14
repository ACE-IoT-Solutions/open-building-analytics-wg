import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
const bytes = (text: string) => Buffer.from(text);
async function ready(page: import("@playwright/test").Page) {
  await page.goto("/#playground");
  await expect(page.getByLabel("Local UTF-8 CSV")).toBeEnabled();
}
test("worked sample evaluates, full results and explicit mapping export, zero requests after ingress", async ({
  page,
}) => {
  await ready(page);
  const before = await page.evaluate(() => ({
    local: { ...localStorage },
    session: { ...sessionStorage },
  }));
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await page.getByLabel("Bundled dataset").selectOption("g36.mzvav.fc01");
  await page.getByRole("button", { name: "Load bundled sample" }).click();
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Run local screening" }).click();
  await expect(
    page.getByRole("heading", { name: "Screening results" }),
  ).toBeVisible();
  const exported = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download selected full CSV results" })
    .click();
  const csv = await (await exported).createReadStream();
  const chunks = [];
  for await (const chunk of csv!) chunks.push(chunk);
  const result = Buffer.concat(chunks).toString();
  expect(result).toContain("timestamp_unix_seconds,job,rule,raw,confirmed");
  expect(result.split("\r\n").filter(Boolean).length).toBeGreaterThan(2);
  const mapped = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download mapping JSON" }).click();
  const stream = await (await mapped).createReadStream();
  const parts = [];
  for await (const chunk of stream!) parts.push(chunk);
  const mapping = JSON.parse(Buffer.concat(parts).toString());
  expect(mapping.mapping.roles.supply_fan_operating_status.column).toBe(
    "supply_fan_operating_status",
  );
  expect(mapping).not.toHaveProperty("rows");
  expect(requests).toEqual([]);
  expect(
    await page.evaluate(() => ({
      local: { ...localStorage },
      session: { ...sessionStorage },
    })),
  ).toEqual(before);
  await page.getByRole("button", { name: "Clear local data" }).click();
  await expect(page.getByRole("heading", { name: /^Loaded:/ })).toHaveCount(0);
});
test("uploaded alias headers bind safely, quotes and explicit units survive native evaluation", async ({
  page,
}) => {
  await ready(page);
  const requests: string[] = [];
  page.on("request", (r) => requests.push(r.url()));
  await page.getByLabel("Local UTF-8 CSV").setInputFiles({
    name: "local.csv",
    mimeType: "text/csv",
    buffer: bytes(
      'ts,epoch,__proto__,"command,quoted",proof,mode\r\n2026-01-01T00:00:00Z,0.1,0.25,100,1,0\r\n2026-01-01T00:01:00Z,0.1,0.25,100,1,0\r\n',
    ),
  });
  await expect(
    page.getByRole("heading", { name: "Loaded: local.csv" }),
  ).toBeVisible();
  await page
    .getByRole("combobox", { name: "Equipment type", exact: true })
    .selectOption("multi-zone-vav-ahu");
  await page
    .getByRole("combobox", { name: "Timestamp column", exact: true })
    .selectOption("ts");
  await page
    .getByRole("combobox", { name: "Native rule", exact: true })
    .selectOption("g36.mzvav.fc01");
  await page.getByRole("button", { name: "Add configuration" }).click();
  for (const [role, header] of Object.entries({
    discharge_air_static_pressure: "epoch",
    discharge_air_static_pressure_setpoint: "__proto__",
    supply_fan_speed_command: "command,quoted",
    supply_fan_operating_status: "proof",
    zone_group_mode_last_changed_at: "mode",
  }))
    await page
      .getByRole("combobox", { name: `${role} column`, exact: true })
      .selectOption(header);
  for (const role of [
    "discharge_air_static_pressure",
    "discharge_air_static_pressure_setpoint",
  ])
    await page
      .getByRole("combobox", { name: `${role} source unit`, exact: true })
      .selectOption("kPa");
  await page.locator(".configuration").first().locator("summary").click();
  await page
    .getByLabel("Pressure averaging window (s)", { exact: true })
    .fill("0");
  await page
    .getByLabel("Fault confirmation delay (s)", { exact: true })
    .fill("0");
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Run local screening" }).click();
  await expect(
    page.getByRole("region", { name: "Per-rule results" }),
  ).toContainText("fault");
  expect(requests).toEqual([]);
});
test("malformed CSV and ambiguous LBNL clocks fail visibly without fabricated evidence", async ({
  page,
}) => {
  await ready(page);
  await page.getByLabel("Local UTF-8 CSV").setInputFiles({
    name: "bad.csv",
    mimeType: "text/csv",
    buffer: bytes("x,x\n1,2"),
  });
  await expect(page.getByRole("alert")).toContainText("Duplicate CSV headers");
  await page.getByLabel("Bundled dataset").selectOption("lbnl-baseline");
  await page.getByRole("button", { name: "Load bundled sample" }).click();
  await expect(page.locator(".notice")).toContainText("assessment is blocked");
  await expect(
    page.getByRole("link", { name: "LBNL source evidence and limits" }),
  ).toHaveAttribute("href", "#rules/g36.mzvav.fc13");
  await expect(
    page.getByRole("combobox", { name: "Timestamp column", exact: true }),
  ).toHaveValue("");
  await expect(
    page.getByRole("button", { name: "Run local screening" }),
  ).toBeDisabled();
});
test("keyboard and axe in both themes, narrow viewport has no page overflow", async ({
  page,
}) => {
  await ready(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByLabel("Bundled dataset").selectOption("g36.mzvav.fc06");
  await page.getByRole("button", { name: "Load bundled sample" }).click();
  for (const theme of ["light", "dark"]) {
    await page.getByLabel("Theme", { exact: true }).selectOption(theme);
    const report = await new AxeBuilder({ page }).analyze();
    expect(report.violations).toEqual([]);
  }
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await page.getByRole("checkbox").focus();
  await page.keyboard.press("Space");
  await expect(page.getByRole("checkbox")).toBeChecked();
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("button", { name: "Run local screening" }),
  ).toBeFocused();
});

test("failed replacement upload clears all old results before size or File I/O errors", async ({
  page,
}) => {
  const { mkdirSync, writeFileSync, truncateSync } = await import("node:fs");
  mkdirSync("/tmp/oba-playground-inputs", { recursive: true });
  const oversized = "/tmp/oba-playground-inputs/oversized.csv";
  writeFileSync(oversized, "");
  truncateSync(oversized, 64 * 1024 * 1024 + 1);
  await ready(page);
  async function evaluateSample() {
    await page.getByLabel("Bundled dataset").selectOption("g36.mzvav.fc01");
    await page.getByRole("button", { name: "Load bundled sample" }).click();
    await page.getByRole("checkbox").check();
    await page.getByRole("button", { name: "Run local screening" }).click();
    await expect(page.locator("#playground-results-heading")).toBeVisible();
  }
  await evaluateSample();
  await page.getByLabel("Local UTF-8 CSV").setInputFiles(oversized);
  await expect(page.getByRole("alert")).toContainText("64 MiB");
  await expect(page.locator("#playground-results-heading")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: /^Loaded:/ })).toHaveCount(0);
  await evaluateSample();
  await page.evaluate(() => {
    Object.defineProperty(File.prototype, "arrayBuffer", {
      configurable: true,
      value: () => Promise.reject(new Error("Unreadable local file")),
    });
  });
  await page.getByLabel("Local UTF-8 CSV").setInputFiles({
    name: "unreadable.csv",
    mimeType: "text/csv",
    buffer: bytes("x\n1"),
  });
  await expect(page.getByRole("alert")).toContainText("Unreadable local file");
  await expect(page.locator("#playground-results-heading")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: /^Loaded:/ })).toHaveCount(0);
});
