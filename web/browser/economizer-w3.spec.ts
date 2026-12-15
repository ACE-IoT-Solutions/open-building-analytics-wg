import {
  positive,
  observeEconomizerWorker,
  nativeTransport,
} from "./economizer-preview-client";
import { expect, test, type Page, type Locator } from "@playwright/test";
import { readFileSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
test.beforeEach(({ page }) => {
  observeEconomizerWorker(page);
});
const cards = Array.from({ length: 6 }, (_, index) =>
  JSON.parse(
    readFileSync(
      `src/data/generated/rule-openfdd.econ-${index + 1}.json`,
      "utf8",
    ),
  ),
);
async function chartLabelLayout(view: Locator) {
  return view.locator("svg").evaluate((svg) => {
    const label = [...svg.querySelectorAll("text")].find(
      (node) => node.textContent === "confirmed",
    )!;
    const bounds = label.getBBox();
    const mark = svg.querySelector<SVGCircleElement>("[data-confirmed-index]")!;
    return {
      clearance:
        mark.cx.baseVal.value - mark.r.baseVal.value - bounds.x - bounds.width,
      renderedFontPixels:
        (parseFloat(getComputedStyle(label).fontSize) *
          svg.getBoundingClientRect().width) /
        svg.viewBox.baseVal.width,
    };
  });
}
async function downloadNative(page: Page) {
  const promise = page.waitForEvent("download");
  await page
    .getByRole("button", { name: "Download exact native result JSON" })
    .click();
  return JSON.parse(readFileSync((await (await promise).path())!, "utf8"));
}
test("all six literal worked examples run natively with exact source sidecars and indexed marks", async ({
  page,
}, info) => {
  test.skip(!positive, "Explicit negative artifact mode");
  await page.setViewportSize({ width: 1440, height: 1000 });
  for (const card of cards) {
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("button", {
        name: "Load worked example and evaluate natively",
      }),
    ).toBeEnabled();
    await page
      .getByRole("button", {
        name: "Load worked example and evaluate natively",
      })
      .click();
    const vector = card.economizerVectors.find(
      (item: { case: { id: string } }) => item.case.id === card.workedExample,
    );
    const view = page.getByRole("region", {
      name: "Observation-index native result view",
      exact: true,
    });
    await expect(view).toHaveAttribute("data-view-index", "0");
    const actual = await downloadNative(page);
    expect(actual).toEqual(vector.expected);
    const raw = await view
      .locator("[data-raw-index]")
      .evaluateAll((nodes) =>
        nodes.map((node) => node.getAttribute("data-value") === "true"),
      );
    const confirmed = await view
      .locator("[data-confirmed-index]")
      .evaluateAll((nodes) =>
        nodes.map((node) => node.getAttribute("data-value") === "true"),
      );
    expect(raw).toEqual(actual.raw.slice(0, 200));
    expect(confirmed).toEqual(actual.confirmed.slice(0, 200));
    expect((await chartLabelLayout(view)).clearance).toBeGreaterThan(12);
    if (card.id === "openfdd.econ-5") {
      const screenshot = info.outputPath("econ-chart-desktop.png");
      await view.screenshot({ path: screenshot });
      await info.attach("econ-chart-desktop", {
        path: screenshot,
        contentType: "image/png",
      });
    }
    await expect(view.locator("[data-original-clock]")).toHaveText(
      vector.input[0].timestamp_utc,
    );
    if (vector.weather !== undefined)
      await expect(page.getByText(/source files:/)).toContainText(
        "weather.csv",
      );
    await page.getByLabel("Observation scrubber", { exact: true }).focus();
    await page
      .getByLabel("Observation scrubber", { exact: true })
      .press("ArrowRight");
    await expect(view).toHaveAttribute("data-view-index", "1");
  }
});
test("continuous parameter controls change actual native outcome", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  await page.goto("./#rules/openfdd.econ-2");
  await expect(
    page.getByRole("button", {
      name: "Load worked example and evaluate natively",
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Literal worked example", { exact: true })
    .selectOption("base-fault");
  await page
    .getByRole("button", { name: "Load worked example and evaluate natively" })
    .click();
  const before = await downloadNative(page);
  expect(before.raw.some(Boolean)).toBe(true);
  const control = page.locator("#econ-parameter-econ2_damper");
  await expect(control).toHaveAttribute("step", "any");
  const view = page.getByRole("region", {
    name: "Observation-index native result view",
    exact: true,
  });
  const token = await view.getAttribute("data-token");
  await control.fill("90");
  await expect(view).not.toHaveAttribute("data-token", token!);
  await expect(view).toHaveAttribute("data-view-index", "0");
  const after = await downloadNative(page);
  expect(after.raw.every((value: boolean) => value === false)).toBe(true);
  expect(after.confirmed.every((value: boolean) => value === false)).toBe(true);
});
test("worker bounded reads retain broad clocks original inputs and exact native marks", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  const request = JSON.parse(
    readFileSync(
      new URL(
        "../../docs/evidence/openfdd-economizer-browser-w3-20261215/_generated/frozen-corpus/requests.jsonl",
        import.meta.url,
      ),
      "utf8",
    )
      .split("\n")
      .find((line) => line && JSON.parse(line).ruleId === "openfdd.econ-2")!,
  );
  request.frame.timestamps = [
    "0001-01-01T00:00:00.000001Z",
    "0001-01-01T00:00:00.000002Z",
    "0001-01-01T00:00:00.000003Z",
  ];
  await page.goto("./#rules/openfdd.econ-2");
  const actual = await nativeTransport(
    page,
    async (EconomizerEngine, request) => {
      const engine = new EconomizerEngine();
      const snap = await engine.evaluate(
        request.ruleId,
        JSON.stringify(request),
      );
      const output = JSON.parse((await engine.export(snap.token)).resultJson);
      const rows = await engine.window(snap.token, 0, 200);
      let oversized = "";
      try {
        await engine.window(snap.token, 0, 201);
      } catch (error) {
        oversized = (error as { code: string }).code;
      }
      engine.close();
      return { output, rows, oversized };
    },
    request,
  );
  expect(actual.rows).toHaveLength(3);
  expect(actual.oversized).toBe("invalid_input");
  for (let index = 0; index < 3; index++) {
    expect(actual.rows[index].timestamp).toBe(request.frame.timestamps[index]);
    expect(actual.rows[index].values).toEqual(
      Object.fromEntries(
        Object.entries(request.frame.columns).map(([name, values]) => [
          name,
          (values as unknown[])[index],
        ]),
      ),
    );
    expect(actual.rows[index].raw).toBe(actual.output.raw[index]);
    expect(actual.rows[index].confirmed).toBe(actual.output.confirmed[index]);
  }
});
test("mobile trends support keyboard and axe with bounded finite SVG geometry", async ({
  page,
}, info) => {
  test.skip(!positive, "Explicit negative artifact mode");
  await page.setViewportSize({ width: 390, height: 844 });
  for (const card of cards) {
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("button", {
        name: "Load worked example and evaluate natively",
      }),
    ).toBeEnabled();
    await page
      .getByRole("button", {
        name: "Load worked example and evaluate natively",
      })
      .click();
    const view = page.getByRole("region", {
      name: "Observation-index native result view",
      exact: true,
    });
    await expect(view).toHaveAttribute("data-view-index", "0");
    const axe = await new AxeBuilder({ page })
      .include("#economizer-workspace")
      .analyze();
    expect(axe.violations).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    expect(await view.locator("svg").innerHTML()).not.toMatch(/NaN|Infinity/);
    const layout = await chartLabelLayout(view);
    expect(layout.clearance).toBeGreaterThan(12);
    expect(layout.renderedFontPixels).toBeGreaterThanOrEqual(14);
    const chart = view.getByRole("region", {
      name: "Scrollable observation-index chart",
      exact: true,
    });
    const screenshot = info.outputPath(`${card.id}-mobile-chart.png`);
    await view.screenshot({ path: screenshot });
    await info.attach(`${card.id}-mobile-chart`, {
      path: screenshot,
      contentType: "image/png",
    });
    await chart.focus();
    await chart.press("ArrowRight");
    await expect
      .poll(() => chart.evaluate((element) => element.scrollLeft))
      .toBeGreaterThan(0);
    await page.getByLabel("Observation scrubber", { exact: true }).focus();
    await page
      .getByLabel("Observation scrubber", { exact: true })
      .press("ArrowRight");
    await expect(view).toHaveAttribute("data-view-index", "1");
  }
});

test("real broad-calendar CSV trends break missing cells and keep extreme geometry finite", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  const card = cards[1],
    vector = card.economizerVectors.find(
      (item: { case: { id: string } }) => item.case.id === "base-fault",
    );
  const rows = Array.from({ length: 4 }, (_, index) => ({
    ...vector.input[0],
    timestamp_utc: `0001-01-01T00:${String(index * 5).padStart(2, "0")}:00.000001Z`,
    trace:
      index === 1
        ? ""
        : String(
            index === 0
              ? -Number.MAX_VALUE
              : index === 2
                ? Number.MAX_VALUE
                : 0,
          ),
    outdoor_air_intake_damper_position_command: index === 1 ? "" : "43",
  }));
  const { literalCsv } = await import("../src/lib/economizer/examples");
  await page.goto("./#rules/openfdd.econ-2");
  await expect(
    page.getByRole("button", {
      name: "Evaluate native economizer",
      exact: true,
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Explicit economizer binding JSON", { exact: true })
    .fill(JSON.stringify(vector.case.economizerBinding));
  await page
    .getByLabel("Parameter overrides JSON", { exact: true })
    .fill('{"confirmationSeconds":0}');
  await page
    .getByLabel("UTC calendar timestamp column", { exact: true })
    .fill("timestamp_utc");
  await page
    .getByLabel("Equipment identity column (optional)", { exact: true })
    .fill("equipment_id");
  const outbound: string[] = [];
  page.on("request", (request) => {
    if (!/^(blob|data):/.test(request.url())) outbound.push(request.url());
  });
  await page.getByLabel("History CSV", { exact: true }).setInputFiles({
    name: "broad-missing-extreme.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(literalCsv(rows)),
  });
  await page
    .getByRole("button", { name: "Evaluate native economizer", exact: true })
    .click();
  const view = page.getByRole("region", {
    name: "Observation-index native result view",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  await view.getByRole("combobox").selectOption("trace");
  await expect(view.locator("[data-input-segment]")).toHaveCount(2);
  await expect(view.locator("[data-input-index]")).toHaveCount(3);
  expect(await view.locator("svg").innerHTML()).not.toMatch(/NaN|Infinity/);
  const native = await downloadNative(page);
  expect(native.raw).toEqual([true, false, true, true]);
  expect(native.confirmed).toEqual(native.raw);
  await page
    .getByLabel("Original observation index (zero based)", { exact: true })
    .fill("2");
  await expect(view).toHaveAttribute("data-view-index", "2");
  await expect(view.locator("[data-original-clock]")).toHaveText(
    rows[2].timestamp_utc,
  );
  expect(outbound).toEqual([]);
});

test("rapid parameter edits coalesce real native calls and every later edit computes fresh", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  await page.goto("./#rules/openfdd.econ-2");
  await expect(
    page.getByRole("button", {
      name: "Load worked example and evaluate natively",
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Literal worked example", { exact: true })
    .selectOption("base-fault");
  await page
    .getByRole("button", { name: "Load worked example and evaluate natively" })
    .click();
  const view = page.getByRole("region", {
    name: "Observation-index native result view",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  const first = await view.getAttribute("data-token");
  await page.evaluate(() => {
    const original = Worker.prototype.postMessage;
    (
      window as unknown as { nativeParameterCalls: number }
    ).nativeParameterCalls = 0;
    Worker.prototype.postMessage = function (
      message: unknown,
      options?: Transferable[] | StructuredSerializeOptions,
    ) {
      if (
        message &&
        typeof message === "object" &&
        "type" in message &&
        message.type === "parameters"
      )
        (window as unknown as { nativeParameterCalls: number })
          .nativeParameterCalls++;
      Reflect.apply(original, this, [message, options]);
    };
    const control = document.querySelector<HTMLInputElement>(
      "#econ-parameter-econ2_damper",
    )!;
    for (const value of ["42.125", "44.5", "90"]) {
      control.value = value;
      control.dispatchEvent(new Event("input", { bubbles: true }));
    }
  });
  await expect(view).not.toHaveAttribute("data-token", first!);
  await expect(view).toHaveAttribute("data-view-index", "0");
  expect(
    (await downloadNative(page)).raw.every((value: boolean) => value === false),
  ).toBe(true);
  expect(
    await page.evaluate(
      () =>
        (window as unknown as { nativeParameterCalls: number })
          .nativeParameterCalls,
    ),
  ).toBe(1);
  const second = await view.getAttribute("data-token");
  await page.locator("#econ-parameter-econ2_damper").dispatchEvent("input");
  await expect(view).not.toHaveAttribute("data-token", second!);
  await expect(view).toHaveAttribute("data-view-index", "0");
  expect(
    await page.evaluate(
      () =>
        (window as unknown as { nativeParameterCalls: number })
          .nativeParameterCalls,
    ),
  ).toBe(2);
});

test("failed CSV replacement releases prior inputs and weather parse errors keep their boundary", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  const { cohort } = await import("./economizer-w3-fixtures");
  const fixture = cohort(cards[2], 3);
  await page.goto("./#rules/openfdd.econ-3");
  const actual = await nativeTransport(
    page,
    async (EconomizerEngine, fixture) => {
      const engine = new EconomizerEngine();
      const command = {
        type: "csv" as const,
        ruleId: fixture.ruleId,
        bytes: new TextEncoder().encode(fixture.csv).buffer,
        clock: "timestamp_utc",
        identity: "equipment_id",
        weatherClock: "timestamp_utc",
        bindingJson: fixture.bindingJson,
        paramsJson: fixture.paramsJson,
      };
      const first = await engine.csv({
        ...command,
        bytes: command.bytes.slice(0),
      });
      const failures = [];
      for (const operation of [
        () =>
          engine.csv({
            ...command,
            bytes: command.bytes.slice(0),
            weatherBytes: new TextEncoder().encode('"unclosed').buffer,
          }),
        () => engine.parameters(fixture.ruleId, "{}"),
        () => engine.export(first.token),
      ]) {
        try {
          await operation();
          failures.push({ code: "unexpected_success", path: "" });
        } catch (error) {
          const value = error as { code: string; path: string };
          failures.push({ code: value.code, path: value.path });
        }
      }
      engine.close();
      return failures;
    },
    fixture,
  );
  expect(actual).toEqual([
    { code: "invalid_input", path: "/weather/csv" },
    { code: "invalid_input", path: "/input" },
    { code: "stale_snapshot", path: "/snapshotToken" },
  ]);
});
