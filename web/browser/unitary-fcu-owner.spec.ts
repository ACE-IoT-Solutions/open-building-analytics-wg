/** Actual shipping-worker owner contract; no app test hooks or timing. */
import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { fcuCases } from "./unitary-fcu-fixtures";
import {
  observeUnitaryFCUWorker,
  unitaryFCUTransport,
} from "./unitary-fcu-preview-client";
if (process.env.FCU_FIXTURE_KIND === "positive") {
  test("owned worker preserves all272 raw envelopes and invalidates on every read error", async ({
    page,
  }) => {
    const corpus = JSON.parse(
      readFileSync(process.env.FCU_OWNER_INPUTS!, "utf8"),
    ) as { ruleId: string; request: string }[];
    const observed = JSON.parse(
      readFileSync(process.env.FCU_OWNER_OBSERVED!, "utf8"),
    ).rows as { raw: string }[];
    const witness = fcuCases.find((c) => c.id.endsWith("fc02-healthy"))!;
    observeUnitaryFCUWorker(page);
    await page.goto("./#rules/" + witness.ruleId);
    await page
      .getByLabel("Original FCU request JSON", { exact: true })
      .fill(witness.request);
    await page
      .getByRole("button", { name: "Evaluate native FCU", exact: true })
      .click();
    await expect(
      page.getByRole("region", {
        name: "Complete native FCU result",
        exact: true,
      }),
    ).toBeVisible();
    const result = await unitaryFCUTransport(
      page,
      async (Engine, arg) => {
        const engine = new Engine();
        const failures: string[] = [];
        try {
          for (const [i, c] of arg.corpus.entries()) {
            const expected = arg.raw[i];
            try {
              const snapshot = await engine.evaluate(c.ruleId, c.request);
              const exported = await engine.export(snapshot.token);
              if (
                exported.requestJson !== c.request ||
                exported.resultJson !== expected
              )
                failures.push(`bytes:${i}`);
            } catch (e) {
              if ((e as { nativeJson?: string }).nativeJson !== expected)
                failures.push(`error:${i}`);
            }
          }
          const evaluate = () =>
            engine.evaluate(arg.witness.ruleId, arg.witness.request);
          const mustFail = async (
            work: () => Promise<unknown>,
            code: string,
            path: string,
          ) => {
            try {
              await work();
              failures.push(`admitted:${code}:${path}`);
            } catch (e) {
              const error = e as { code: string; path: string };
              if (error.code !== code || error.path !== path)
                failures.push(`wrong:${code}:${path}`);
            }
          };
          let current = await evaluate();
          const old = current.token;
          current = await evaluate();
          await mustFail(
            () => engine.read(old, "rows", 0),
            "stale_snapshot",
            "/token",
          );
          await mustFail(
            () => engine.export(current.token),
            "stale_snapshot",
            "/token",
          );
          for (const index of [
            -1,
            0.5,
            NaN,
            Infinity,
            Number.MAX_SAFE_INTEGER + 1,
          ]) {
            current = await evaluate();
            await mustFail(
              () => engine.read(current.token, "rows", index),
              "worker_transport",
              "/start",
            );
            await mustFail(
              () => engine.export(current.token),
              "stale_snapshot",
              "/token",
            );
          }
          current = await evaluate();
          for (const index of [-0, 2 ** 32, Number.MAX_SAFE_INTEGER]) {
            const view = await engine.read(current.token, "rows", index);
            if (
              !Object.is(view.start, index) ||
              (index > 0 && view.rows.length)
            )
              failures.push(`index:${index}`);
          }
          await engine.clear();
          await mustFail(
            () => engine.export(current.token),
            "stale_snapshot",
            "/token",
          );
        } finally {
          engine.close();
        }
        return failures;
      },
      { corpus, raw: observed.map((row) => row.raw), witness },
    );
    expect(result).toEqual([]);
  });
}
