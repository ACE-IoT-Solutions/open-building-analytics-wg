import { expect, test } from "@playwright/test";
import { resetTrimCohort } from "./reset-trim-fixtures";
import {
  observeResetTrimWorker,
  resetTrimTransport,
} from "./reset-trim-preview-client";

test("owned complete native output preserves window metadata, errors and token lifecycle", async ({
  page,
}) => {
  observeResetTrimWorker(page);
  await page.goto("./#rules/openfdd.reset-1");
  const evidence = await resetTrimTransport(
    page,
    async (Engine, fixture) => {
      const engine = new Engine();
      try {
        const request = JSON.stringify(fixture.request);
        const initial = await engine.evaluate(fixture.ruleId, request, -0);
        if (!Object.is(initial.timeline.start, -0))
          throw Error("initial negative zero lost");
        const raw = (await engine.export(initial.token)).resultJson;
        const full = JSON.parse(raw);
        const rows = [];
        for (let start = 0; start < 2000; start += 137)
          rows.push(
            ...(await engine.window(initial.token, "timeline", start, 137))
              .rows,
          );
        if (JSON.stringify(rows) !== JSON.stringify(full.timeline))
          throw Error("complete pagination differs");
        const zero = await engine.window(initial.token, "timeline", -0, 1);
        if (!Object.is(zero.start, -0)) throw Error("page negative zero lost");
        const last = await engine.window(
          initial.token,
          "timeline",
          Number.MAX_SAFE_INTEGER,
          200,
        );
        if (last.start !== Number.MAX_SAFE_INTEGER || last.rows.length)
          throw Error("safe integer wrapped");
        for (const [start, count] of [
          [-1, 200],
          [0, 0],
          [NaN, 200],
          [0, 201],
        ]) {
          try {
            await engine.window(initial.token, "timeline", start, count);
            throw Error("bad window accepted");
          } catch (error) {
            if ((error as { code: string }).code !== "invalid_window")
              throw error;
          }
          if ((await engine.export(initial.token)).resultJson !== raw)
            throw Error("read-only error lost result");
        }
        try {
          await engine.evaluate(fixture.ruleId, "{}", NaN);
          throw Error("bad native request accepted");
        } catch (error) {
          if ((error as { code: string }).code !== "shape") throw error;
        }
        try {
          await engine.export(initial.token);
          throw Error("old token survived failed evaluation");
        } catch (error) {
          if ((error as { code: string }).code !== "stale_snapshot")
            throw error;
        }
        const fresh = await engine.evaluate(fixture.ruleId, request);
        await engine.invalidate();
        try {
          await engine.export(fresh.token);
          throw Error("invalidated token survived");
        } catch (error) {
          if ((error as { code: string }).code !== "stale_snapshot")
            throw error;
        }
        return {
          rows: rows.length,
          metadata: true,
          priorities: true,
          lifecycle: true,
        };
      } finally {
        engine.close();
      }
    },
    resetTrimCohort("openfdd.reset-1", 2000),
  );
  expect(evidence).toEqual({
    rows: 2000,
    metadata: true,
    priorities: true,
    lifecycle: true,
  });
});
