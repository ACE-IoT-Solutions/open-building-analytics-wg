import { expect, test, type Page } from "@playwright/test";
import { writeFileSync, readFileSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
import {
  vpaccCards,
  vpaccRequests,
  vpaccExpected,
} from "./vpacc-native-fixtures";
import { observeVpaccWorker, vpaccTransport } from "./vpacc-preview-client";
test.beforeEach(({ page }) => observeVpaccWorker(page));
async function result(page: Page) {
  const pending = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download full rich native VPACC JSON" })
    .click();
  return JSON.parse(readFileSync((await (await pending).path())!, "utf8"));
}
test("actual VPACC browser worker matches all85 independent rich hand histories", async ({
  page,
}, info) => {
  await page.goto("./#rules/vpacc.airflow");
  const actual = await vpaccTransport(
    page,
    async (VpaccEngine, requests) => {
      const engine = new VpaccEngine(),
        results = [];
      for (const request of requests) {
        try {
          const snapshot = await engine.evaluate(
            JSON.parse(request).ruleId,
            request,
          );
          results.push(
            JSON.parse((await engine.export(snapshot.token)).resultJson),
          );
        } catch (error) {
          const value = error as {
            nativeJson?: string;
            code: string;
            path: string;
          };
          if (!value.nativeJson) throw error;
          results.push(JSON.parse(value.nativeJson));
        }
      }
      engine.close();
      return results;
    },
    vpaccRequests,
  );
  const file = info.outputPath("vpacc85-actual.json");
  writeFileSync(file, JSON.stringify(actual));
  await info.attach("vpacc85-actual", {
    path: file,
    contentType: "application/json",
  });
  expect(actual).toHaveLength(85);
  for (let index = 0; index < 85; index++)
    expect(actual[index], vpaccExpected[index].identity).toEqual(
      vpaccExpected[index].expected,
    );
});
test("three worked native charts retain original Pandas S/T projections and commissioned limits", async ({
  page,
}) => {
  for (const card of vpaccCards) {
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("button", {
        name: "Load hand preset and evaluate natively",
      }),
    ).toBeEnabled();
    await page
      .getByRole("button", { name: "Load hand preset and evaluate natively" })
      .click();
    const view = page.getByRole("region", {
      name: "Native signed VPACC observation view",
      exact: true,
    });
    await expect(view).toHaveAttribute("data-view-index", "0");
    const vector = card.vectors.find(
        (item: { case: { id: string } }) => item.case.id === card.workedExample,
      ),
      actual = await result(page);
    expect(actual.raw).toEqual(vector.expected.raw);
    expect(actual.confirmed).toEqual(vector.expected.confirmed);
    expect(actual.summary).toEqual(vector.expected.summary);
    expect(actual.diagnostics.upperCusum).toEqual(
      vector.expected.diagnostics.upperCusum,
    );
    expect(actual.diagnostics.lowerCusum).toEqual(
      vector.expected.diagnostics.lowerCusum,
    );
    expect(
      await view
        .locator("[data-upper-index]")
        .evaluateAll((nodes) =>
          nodes.map((node) => Number(node.getAttribute("data-value"))),
        ),
    ).toEqual(actual.diagnostics.upperCusum.slice(0, 200));
    expect(
      await view
        .locator("[data-lower-index]")
        .evaluateAll((nodes) =>
          nodes.map((node) => Number(node.getAttribute("data-value"))),
        ),
    ).toEqual(actual.diagnostics.lowerCusum.slice(0, 200));
    await expect(view.locator("[data-limit]")).toHaveCount(2);
    await page
      .getByLabel("VPACC original row index", { exact: true })
      .fill("62");
    await expect(view).toHaveAttribute("data-view-index", "62");
    await expect(
      view.getByRole("region", { name: "Current rich VPACC native row" }),
    ).toContainText("normalizedScore");
  }
});
test("typed string-zero fixture stays unknown and forced-open fixture keeps score null versus reset0", async ({
  page,
}) => {
  await page.goto("./#rules/vpacc.reheat-differential");
  await expect(
    page.getByRole("button", {
      name: "Load hand preset and evaluate natively",
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Scoped educational hand preset", { exact: true })
    .selectOption("invalid-command-0");
  await page
    .getByRole("button", { name: "Load hand preset and evaluate natively" })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Native signed VPACC observation view",
      exact: true,
    }),
  ).toHaveAttribute("data-view-index", "0");
  const actual = await result(page);
  expect(actual.raw.slice(60).every((value: unknown) => value === null)).toBe(
    true,
  );
  expect(
    actual.diagnostics.upperCusum.every((value: number) => Object.is(value, 0)),
  ).toBe(true);
  const frame = await page
    .getByLabel("Original typed frame JSON", { exact: true })
    .inputValue();
  expect(
    JSON.parse(frame).columns.terminal_reheat_position_command.slice(60),
  ).toContain("0");
  await page
    .getByLabel("Scoped educational hand preset", { exact: true })
    .selectOption("open-reset-nonzero-mean-discriminator");
  await page
    .getByRole("button", { name: "Load hand preset and evaluate natively" })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Native signed VPACC observation view",
      exact: true,
    }),
  ).toHaveAttribute("data-view-index", "0");
  const opened = await result(page);
  const reset = opened.diagnostics.resetReasons.findIndex((reasons: string[]) =>
    reasons.includes("commanded_open_reset"),
  );
  expect(reset).toBeGreaterThanOrEqual(0);
  expect(opened.diagnostics.error[reset]).toBe(0);
  expect(opened.diagnostics.normalizedScore[reset]).toBeNull();
  expect(opened.diagnostics.upperCusum[reset]).toBe(0);
  expect(opened.diagnostics.lowerCusum[reset]).toBe(0);
  expect(opened.raw[reset]).toBe(false);
});
test("coverage policy reevaluates native result without fitting calibration and edits release output", async ({
  page,
}) => {
  await page.goto("./#rules/vpacc.airflow");
  await expect(
    page.getByRole("button", {
      name: "Load hand preset and evaluate natively",
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Scoped educational hand preset", { exact: true })
    .selectOption("healthy");
  await page
    .getByRole("button", { name: "Load hand preset and evaluate natively" })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Native signed VPACC observation view",
      exact: true,
    }),
  ).toHaveAttribute("data-view-index", "0");
  expect((await result(page)).summary.status).toBe("pass");
  await page.locator("#vpacc-coverage-floor").fill("1");
  await expect(
    page.getByRole("region", { name: "Rich native VPACC assessment" }),
  ).toContainText("insufficient_coverage");
  expect((await result(page)).summary.status).toBe("not_assessed");
  await page
    .getByLabel("Explicit structural, thermal and calibration binding JSON", {
      exact: true,
    })
    .fill("{}");
  await expect(
    page.getByRole("button", { name: "Download full rich native VPACC JSON" }),
  ).toBeDisabled();
  await expect(
    page.getByRole("region", { name: "Rich native VPACC assessment" }),
  ).toHaveCount(0);
});
test("scoped presets remain local mobile keyboard accessible native charts", async ({
  page,
}, info) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const card of vpaccCards) {
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("button", {
        name: "Load hand preset and evaluate natively",
      }),
    ).toBeEnabled();
    const outbound: string[] = [];
    const track = (request: import("@playwright/test").Request) => {
      if (!/^(blob|data):/.test(request.url())) outbound.push(request.url());
    };
    page.on("request", track);
    await page
      .getByRole("button", { name: "Load hand preset and evaluate natively" })
      .click();
    const view = page.getByRole("region", {
      name: "Native signed VPACC observation view",
      exact: true,
    });
    await expect(view).toHaveAttribute("data-view-index", "0");
    await page
      .getByLabel("VPACC observation scrubber", { exact: true })
      .focus();
    await page
      .getByLabel("VPACC observation scrubber", { exact: true })
      .press("ArrowRight");
    await expect(view).toHaveAttribute("data-view-index", "1");
    expect(
      (await new AxeBuilder({ page }).include("#vpacc-workspace").analyze())
        .violations,
    ).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    expect(await view.locator("svg").innerHTML()).not.toMatch(/NaN|Infinity/);
    expect(outbound).toEqual([]);
    const screenshot = info.outputPath(`${card.id}-mobile.png`);
    await page.screenshot({ path: screenshot, fullPage: true });
    await info.attach(`${card.id}-mobile`, {
      path: screenshot,
      contentType: "image/png",
    });
    page.off("request", track);
  }
});
