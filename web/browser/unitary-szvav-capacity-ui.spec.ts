/** Real 100k source upload, all initial cells, original indices and exact full downloads. */
import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createHash } from "node:crypto";
import type { NativeResponse } from "./unitary-szvav-native-fixtures";
const root = process.env.SZVAV_LARGE_INPUTS;
if (!root) throw Error("SZVAV_LARGE_INPUTS is required");
function display(value: unknown): string {
  if (value === null) return "null";
  if (typeof value === "number")
    return Object.is(value, -0) ? "-0.0" : String(value);
  if (Array.isArray(value)) return "[" + value.map(display).join(", ") + "]";
  if (typeof value === "object" && value) {
    const item = value as Record<string, unknown>;
    return (
      "{" +
      Object.keys(item)
        .sort()
        .map((k) => JSON.stringify(k) + ": " + display(item[k]))
        .join(", ") +
      "}"
    );
  }
  return JSON.stringify(value) ?? "";
}
test("real100k UI preserves every field, both cut panels, last indices and full native downloads", async ({
  page,
}) => {
  test.setTimeout(120000);
  const folder = root + "/fc06-real-test-cuts-100000";
  const request = gunzipSync(
    readFileSync(folder + "/request.json.gz"),
  ).toString("utf8");
  const expected = JSON.parse(
    gunzipSync(readFileSync(folder + "/expected.json.gz")).toString("utf8"),
  ) as NativeResponse;
  await page.goto("./#rules/g36.szvav.fc06");
  await page
    .getByRole("radio", { name: "Derived raw profile v1", exact: true })
    .check();
  await page
    .getByLabel("Local SZVAV JSON file", { exact: true })
    .setInputFiles({
      name: "complete100k.json",
      mimeType: "application/json",
      buffer: Buffer.from(request),
    });
  await expect(
    page.getByLabel("Original SZVAV request JSON", { exact: true }),
  ).toHaveValue(request);
  await page
    .getByRole("button", { name: "Evaluate native SZVAV", exact: true })
    .click();
  const active = page.getByRole("region", {
    name: "Complete native SZVAV result",
    exact: true,
  });
  await expect(active).toBeVisible();
  const observations = active.getByRole("region", {
    name: "Native observation rows",
    exact: true,
  });
  const segments = active.getByRole("region", {
    name: "Native held segments",
    exact: true,
  });
  await expect(observations).toContainText("100000 native records");
  await expect(segments).toContainText("100001 native records");
  const fields = [
    "timestampUtc",
    "state",
    "transitionCount",
    "rawReason",
    "operatorSuppression",
    "heldSeconds",
  ] as const;
  const truths = ["raw", "unsuppressedConfirmed", "confirmed"] as const;
  const means = Object.keys(expected.trace.processedMeans).sort();
  const row = (i: number) =>
    Object.fromEntries([
      ...fields.map((k) => [k, expected.trace[k][i]]),
      ...truths.map((k) => [k, expected.result[k][i]]),
      ...means.map((k) => [
        "processedMeans." + k,
        expected.trace.processedMeans[k][i],
      ]),
    ]);
  const rowFields = [
    ...fields,
    ...truths,
    ...means.map((k) => "processedMeans." + k),
  ];
  const segmentFields = [
    ...new Set(expected.trace.segments.flatMap((v) => Object.keys(v))),
  ].sort();
  await expect(observations.locator("thead th")).toHaveText([
    "Native index",
    ...rowFields,
  ]);
  await expect(segments.locator("thead th")).toHaveText([
    "Native index",
    ...segmentFields,
  ]);
  for (const [region, keys, values] of [
    [observations, rowFields, Array.from({ length: 200 }, (_, i) => row(i))],
    [segments, segmentFields, expected.trace.segments.slice(0, 200)],
  ] as const) {
    await expect(region.locator("tbody tr")).toHaveCount(200);
    const cells = await region
      .locator("tbody tr")
      .evaluateAll((rows) =>
        rows.map((r) =>
          Array.from(r.querySelectorAll("td"), (cell) => cell.textContent),
        ),
      );
    expect(cells).toEqual(
      values.map((value, i) => [
        String(i),
        ...keys.map((k) => display(value[k])),
      ]),
    );
  }
  for (const [region, index, keys, value] of [
    [observations, 99999, rowFields, row(99999)],
    [segments, 100000, segmentFields, expected.trace.segments[100000]],
  ] as const) {
    await region.getByRole("spinbutton").fill(String(index));
    await region.getByRole("spinbutton").press("Tab");
    await expect(region.locator("tbody tr")).toHaveCount(1);
    await expect(region.locator("tbody td")).toHaveText([
      String(index),
      ...keys.map((k) => display(value[k])),
    ]);
  }
  const downloads: import("@playwright/test").Download[] = [];
  page.on("download", (d) => downloads.push(d));
  await page
    .getByRole("button", {
      name: "Download original request and exact native response",
      exact: true,
    })
    .click();
  await expect.poll(() => downloads.length).toBe(2);
  for (const download of downloads) {
    const value = readFileSync((await download.path())!, "utf8");
    if (download.suggestedFilename().includes("original-request"))
      expect(value).toBe(request);
    else {
      const old = gunzipSync(readFileSync(folder + "/rust-cli.json.gz"))
        .toString("utf8")
        .replace(/\n$/, "");
      expect(createHash("sha256").update(value).digest("hex")).toBe(
        createHash("sha256").update(old).digest("hex"),
      );
    }
  }
  await page
    .getByRole("button", { name: "Clear SZVAV session", exact: true })
    .click();
  await expect(active).toHaveCount(0);
});
