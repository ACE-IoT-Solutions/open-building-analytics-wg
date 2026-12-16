import { expect, test, type Page } from "@playwright/test";
import { readFileSync, writeFileSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
import {
  resetTrimCards,
  resetTrimCases,
  resetTrimCohort,
} from "./reset-trim-fixtures";
import {
  observeResetTrimWorker,
  resetTrimTransport,
} from "./reset-trim-preview-client";
test.beforeEach(({ page }) => observeResetTrimWorker(page));
async function download(page: Page) {
  const next = page.waitForEvent("download");
  await page
    .getByRole("button", {
      name: "Download exact native response JSON",
      exact: true,
    })
    .click();
  return readFileSync((await (await next).path())!, "utf8");
}
test("all70 literal RESET/TRIM responses match the actual public native worker exactly", async ({
  page,
}, info) => {
  await page.goto("./#rules/openfdd.reset-1");
  const actual = await resetTrimTransport(
    page,
    async (Engine, fixtures) => {
      const engine = new Engine();
      const result = [];
      for (const fixture of fixtures) {
        try {
          const snap = await engine.evaluate(
            fixture.ruleId,
            fixture.requestJson,
          );
          result.push(JSON.parse((await engine.export(snap.token)).resultJson));
        } catch (error) {
          const value = error as { nativeJson?: string };
          if (!value.nativeJson) throw error;
          result.push(JSON.parse(value.nativeJson));
        }
      }
      engine.close();
      return result;
    },
    resetTrimCases,
  );
  const file = info.outputPath("actual70.json");
  writeFileSync(file, JSON.stringify(actual, null, 2));
  await info.attach("actual70", {
    path: file,
    contentType: "application/json",
  });
  expect(actual).toHaveLength(70);
  for (let i = 0; i < 70; i++)
    expect(actual[i], resetTrimCases[i].caseId).toEqual(
      resetTrimCases[i].expected,
    );
});
test("both literal worked examples, source controls and exact native downloads stay local", async ({
  page,
}) => {
  for (const card of resetTrimCards) {
    await page.goto(`./#rules/${card.id}`);
    const load = page.getByRole("button", {
      name: "Load literal request and evaluate natively",
      exact: true,
    });
    await expect(load).toBeEnabled();
    const outbound: string[] = [];
    page.on("request", (r) => outbound.push(r.url()));
    await load.click();
    const view = page.getByRole("region", {
      name: "Exact native RESET/TRIM result",
      exact: true,
    });
    await expect(view).toHaveAttribute("data-view-index", "0");
    const vector = card.resetTrimVectors.find(
      (v: { case: { case_id: string } }) =>
        v.case.case_id === card.workedExample,
    );
    expect(JSON.parse(await download(page))).toEqual(vector.case.expected);
    const before = await page
      .getByLabel("Original raw JSON request", { exact: true })
      .inputValue();
    await expect(page.locator("#reset-trim-confirm_min")).toHaveAttribute(
      "step",
      "any",
    );
    await page.locator("#reset-trim-confirm_min").fill("60");
    await expect(view).toHaveAttribute("data-view-index", "0");
    const after = await page
      .getByLabel("Original raw JSON request", { exact: true })
      .inputValue();
    expect(JSON.parse(after).history).toEqual(JSON.parse(before).history);
    const actual = JSON.parse(await download(page));
    expect(
      actual.timeline.map((r: { confirmed: number }) => r.confirmed),
    ).not.toEqual(
      vector.case.expected.timeline.map(
        (r: { confirmed: number }) => r.confirmed,
      ),
    );
    await page
      .getByLabel("Original raw JSON request", { exact: true })
      .fill("{}");
    await expect(
      page.getByRole("button", {
        name: "Download exact native response JSON",
        exact: true,
      }),
    ).toBeDisabled();
    expect(outbound).toEqual([]);
    page.removeAllListeners("request");
  }
});
test("native availability and source config errors precede history; no generic fallback", async ({
  page,
}) => {
  await page.goto("./#rules/openfdd.reset-1");
  const errors = await resetTrimTransport(
    page,
    async (Engine, fixture) => {
      const engine = new Engine(),
        results = [];
      for (const [id, request] of [
        ["openfdd.unknown-reset", "poison"],
        [
          fixture.ruleId,
          fixture.requestJson
            .replace('"poll_seconds": 300', '"poll_seconds": false')
            .replace('"history": [', '"history": ['),
        ],
      ]) {
        try {
          await engine.evaluate(id, request);
          results.push(null);
        } catch (error) {
          results.push(
            JSON.parse((error as { nativeJson: string }).nativeJson),
          );
        }
      }
      engine.close();
      return results;
    },
    resetTrimCases.find((v) => v.caseId === "R-fault")!,
  );
  expect(errors[0]).toEqual({
    error: { code: "unknown_rule", path: "/ruleId" },
  });
  expect(errors[1]).toEqual({ error: { code: "poll", path: "/poll_seconds" } });
});
test("mobile native tables and three diagrams per rule are keyboard accessible and bounded", async ({
  page,
}, info) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const card of resetTrimCards) {
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("button", {
        name: "Load literal request and evaluate natively",
        exact: true,
      }),
    ).toBeEnabled();
    await page
      .getByRole("button", {
        name: "Load literal request and evaluate natively",
        exact: true,
      })
      .click();
    const view = page.getByRole("region", {
      name: "Exact native RESET/TRIM result",
      exact: true,
    });
    await expect(view).toHaveAttribute("data-view-index", "0");
    await page.getByLabel("Timeline row scrubber", { exact: true }).focus();
    await page.keyboard.press("ArrowRight");
    await expect(view).toHaveAttribute("data-view-index", "1");
    expect(
      (
        await new AxeBuilder({ page })
          .include("#reset-trim-workspace")
          .analyze()
      ).violations,
    ).toEqual([]);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    expect(
      await page
        .getByRole("complementary", {
          name: "RESET/TRIM source profile context",
        })
        .locator(":scope > figure")
        .count(),
    ).toBe(3);
    const file = info.outputPath(`${card.id}-mobile.png`);
    await view.screenshot({ path: file });
    await info.attach(card.id, { path: file, contentType: "image/png" });
  }
});
test("six frozen ordinary JSON sentinel controls retain native kinds and exact refusal order", async ({
  page,
}) => {
  await page.goto("./#rules/openfdd.reset-1");
  const controls = readFileSync(
    new URL(
      "../../packages/rust/crates/oba-rules/src/reset_trim/fixtures/peer-sentinel.jsonl",
      import.meta.url,
    ),
    "utf8",
  )
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));
  const actual = await resetTrimTransport(
    page,
    async (Engine, controls) => {
      const engine = new Engine(),
        values = [];
      for (const control of controls) {
        const id = /"rule_id"\s*:\s*"TRIM-1"/.test(control.line)
          ? "openfdd.trim-1"
          : "openfdd.reset-1";
        try {
          const snapshot = await engine.evaluate(id, control.line);
          values.push(
            JSON.parse((await engine.export(snapshot.token)).resultJson),
          );
        } catch (error) {
          values.push(JSON.parse((error as { nativeJson: string }).nativeJson));
        }
      }
      engine.close();
      return values;
    },
    controls,
  );
  expect(actual).toHaveLength(6);
  for (let i = 0; i < 6; i++)
    expect(actual[i], controls[i].name).toEqual(controls[i].expected);
});
test("full2000-row evaluation and indexed pages match every native field without narrowing", async ({
  page,
}, info) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("./#rules/openfdd.trim-1");
  const fixture = resetTrimCohort("openfdd.trim-1", 2000);
  const actual = await resetTrimTransport(
    page,
    async (Engine, fixture) => {
      const engine = new Engine();
      const snapshot = await engine.evaluate(
        fixture.ruleId,
        JSON.stringify(fixture.request),
      );
      const output = JSON.parse(
        (await engine.export(snapshot.token)).resultJson,
      );
      const view = await engine.window(snapshot.token, "timeline", 1500, 200);
      let refusal = "";
      try {
        await engine.window(snapshot.token, "timeline", 0, 201);
      } catch (error) {
        refusal = (error as { code: string }).code;
      }
      engine.close();
      return { snapshot, output, view, refusal };
    },
    fixture,
  );
  expect(actual.snapshot.timelineCount).toBe(2000);
  expect(actual.output.timeline).toHaveLength(2000);
  expect(actual.view.rows).toEqual(actual.output.timeline.slice(1500, 1700));
  expect(actual.refusal).toBe("invalid_window");
  const editor = page.getByLabel("Original raw JSON request", { exact: true });
  const literal = JSON.stringify(fixture.request);
  await editor.fill(literal);
  await expect(editor).toHaveAttribute("wrap", "off");
  await editor.focus();
  await editor.evaluate((element: HTMLTextAreaElement) =>
    element.setSelectionRange(0, 0),
  );
  await editor.press("End");
  await expect
    .poll(() => editor.evaluate((element) => element.scrollLeft))
    .toBeGreaterThan(0);
  expect(await editor.inputValue()).toBe(literal);
  await page.evaluate(() => {
    const state = { nativeRequests: 0, invalidated: false, cleared: false };
    (window as unknown as { resetUiProof: typeof state }).resetUiProof = state;
    const original = Worker.prototype.postMessage;
    Worker.prototype.postMessage = function (
      message: unknown,
      options?: Transferable[] | StructuredSerializeOptions,
    ) {
      if (
        message &&
        typeof message === "object" &&
        "type" in message &&
        message.type === "evaluate"
      )
        state.nativeRequests++;
      Reflect.apply(original, this, [message, options]);
    };
    const root = document.querySelector("#reset-trim-workspace")!;
    const observer = new MutationObserver(() => {
      const view = root.querySelector(
        '[aria-label="Exact native RESET/TRIM result"]',
      );
      if (view && !view.getAttribute("data-token")) {
        state.invalidated = true;
        const cells = [
          ...view.querySelectorAll(
            '[aria-label="Native RESET/TRIM timeline"] tbody td',
          ),
        ];
        if (cells.length && cells.every((cell) => cell.textContent === ""))
          state.cleared = true;
      }
    });
    observer.observe(root, {
      childList: true,
      attributes: true,
      subtree: true,
    });
  });
  await page
    .getByRole("button", { name: "Evaluate native RESET/TRIM", exact: true })
    .click();
  const view = page.getByRole("region", {
    name: "Exact native RESET/TRIM result",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  await expect(view.locator("[data-native-row]")).toHaveCount(200);
  await page
    .getByLabel("Original response row index", { exact: true })
    .fill("1500");
  await expect(view).toHaveAttribute("data-view-index", "1500");
  await expect(view.locator('[data-native-row="1500"]')).toContainText(
    fixture.request.history[1500].timestamp_utc,
  );
  const prior = await view.getAttribute("data-token");
  await page.locator("#reset-trim-confirm_min").fill("0.125");
  await expect(view).not.toHaveAttribute("data-token", prior!);
  await expect(view).toHaveAttribute("data-view-index", "0");
  const after = await editor.inputValue(),
    marker = '"history":';
  expect(after.slice(after.indexOf(marker) + marker.length, -1)).toBe(
    JSON.stringify(fixture.request.history),
  );
  const fresh = JSON.parse(await download(page));
  expect(fresh.timeline).toHaveLength(2000);
  const keys = [
    "equipment_id",
    "timestamp_utc",
    "held_seconds",
    "gap_after",
    "proof_active",
    "raw_fault",
    "streak_elapsed",
    "confirmed",
  ];
  const cells = await view
    .locator("[data-native-row]")
    .evaluateAll((rows) =>
      rows.map((row) =>
        [...row.querySelectorAll("td")].map((cell) => cell.textContent),
      ),
    );
  expect(cells).toEqual(
    fresh.timeline
      .slice(0, 200)
      .map((row: Record<string, unknown>, index: number) => [
        String(index),
        ...keys.map((key) => String(row[key])),
      ]),
  );
  const proof = await page.evaluate(
    () =>
      (
        window as unknown as {
          resetUiProof: {
            nativeRequests: number;
            invalidated: boolean;
            cleared: boolean;
          };
        }
      ).resetUiProof,
  );
  expect(proof).toEqual({
    nativeRequests: 2,
    invalidated: true,
    cleared: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  const file = info.outputPath("actual2000-mobile-ui.json");
  writeFileSync(
    file,
    JSON.stringify(
      {
        ...proof,
        rows: fresh.timeline.length,
        verifiedRows: cells.length,
        verifiedFields: 9,
        rawHistoryUnchanged: true,
      },
      null,
      2,
    ),
  );
  await info.attach("actual2000-mobile-ui", {
    path: file,
    contentType: "application/json",
  });
});

test("result-only invalidation refuses old exports and permits fresh runs after Clear and errors", async ({
  page,
}) => {
  await page.goto("./#rules/openfdd.reset-1");
  const fixture = resetTrimCases.find((c) => c.caseId === "R-fault")!;
  expect(
    await resetTrimTransport(
      page,
      async (Engine, f) => {
        const e = new Engine();
        const a = await e.evaluate(f.ruleId, f.requestJson);
        const raw = (await e.export(a.token)).resultJson;
        const stale = async (token: string) => {
          try {
            await e.export(token);
            return false;
          } catch (x) {
            return (x as { code: string }).code === "stale_snapshot";
          }
        };
        await e.invalidate();
        if (!(await stale(a.token))) throw Error("stale export");
        const request = JSON.parse(f.requestJson);
        request.parameters.confirm_min = 60;
        const text = JSON.stringify(request);
        const fresh = new Engine();
        const expected = await fresh.evaluate(f.ruleId, text);
        const expectedRaw = (await fresh.export(expected.token)).resultJson;
        fresh.close();
        const b = await e.evaluate(f.ruleId, text);
        if ((await e.export(b.token)).resultJson !== expectedRaw)
          throw Error("stale parameters");
        const pending = e.evaluate(f.ruleId, f.requestJson),
          invalid = e.invalidate();
        const raced = await pending;
        await invalid;
        if (!(await stale(raced.token))) throw Error("race export");
        await e.clear();
        const c = await e.evaluate(f.ruleId, f.requestJson);
        if ((await e.export(c.token)).resultJson !== raw)
          throw Error("clear reseed");
        let rejected = false;
        try {
          await e.evaluate(f.ruleId, "{");
        } catch {
          rejected = true;
        }
        if (!rejected || !(await stale(c.token)))
          throw Error("error lifecycle");
        const d = await e.evaluate(f.ruleId, f.requestJson);
        if ((await e.export(d.token)).resultJson !== raw)
          throw Error("recovery");
        e.close();
        return true;
      },
      fixture,
    ),
  ).toBe(true);
});
