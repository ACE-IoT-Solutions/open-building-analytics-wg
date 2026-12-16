/** Actual shipped worker, full native wire, complete views; no timing. */
import { expect, test, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { szvavCases, szvavIds } from "./unitary-szvav-native-fixtures";
import {
  observeUnitarySZVAVWorker,
  unitarySZVAVTransport,
} from "./unitary-szvav-preview-client";
const positive = process.env.SZVAV_FIXTURE_KIND !== "actual-nim";
const witness = szvavCases.find((c) => c.id === "fc02-healthy")!;
async function load(page: Page) {
  observeUnitarySZVAVWorker(page);
  await page.goto("./#rules/" + witness.ruleId);
  await page
    .getByRole("radio", { name: "Derived raw profile v1", exact: true })
    .check();
  await page
    .getByLabel("Original SZVAV request JSON", { exact: true })
    .fill(witness.request);
  await page
    .getByRole("button", { name: "Evaluate native SZVAV", exact: true })
    .click();
  await expect(
    page.getByRole("region", {
      name: "Complete native SZVAV result",
      exact: true,
    }),
  ).toBeVisible();
}
if (!positive)
  for (const id of szvavIds)
    test(`${id} profile NIM before worker/payload`, async ({ page }) => {
      const workers: string[] = [];
      page.on("worker", (w) => workers.push(w.url()));
      await page.goto("./#rules/" + id);
      await page
        .getByRole("radio", { name: "Derived raw profile v1", exact: true })
        .check();
      await expect(
        page.getByRole("region", {
          name: "SZVAV native workspace",
          exact: true,
        }),
      ).toContainText("unavailable");
      await expect(
        page.getByLabel("Original SZVAV request JSON", { exact: true }),
      ).toHaveCount(0);
      await expect(
        page.getByRole("button", {
          name: "Evaluate native SZVAV",
          exact: true,
        }),
      ).toHaveCount(0);
      expect(workers.filter((w) => w.includes("unitarySZVAV"))).toEqual([]);
    });
if (positive) {
  test("all253 literal complete worker envelopes, all projected fields and exact native bytes", async ({
    page,
  }) => {
    await load(page);
    const failures = await unitarySZVAVTransport(
      page,
      async (Engine, cases) => {
        const engine = new Engine(),
          failures: string[] = [];
        const equal = (a: unknown, b: unknown): boolean =>
          typeof a === "number" && typeof b === "number"
            ? Object.is(a, b)
            : a === null ||
                b === null ||
                typeof a !== "object" ||
                typeof b !== "object"
              ? a === b
              : Object.keys(a).length === Object.keys(b).length &&
                Object.keys(a).every(
                  (k) =>
                    k in b &&
                    equal(
                      (a as Record<string, unknown>)[k],
                      (b as Record<string, unknown>)[k],
                    ),
                );
        try {
          for (const c of cases) {
            try {
              const s = await engine.evaluate(c.ruleId, c.request),
                full = await engine.export(s.token);
              if (
                full.requestJson !== c.request ||
                full.resultJson !== c.nativeRaw ||
                !equal(JSON.parse(full.resultJson), c.expected)
              )
                failures.push(c.id + ":full");
              if (
                !equal(s.summary, c.expected.result.summary) ||
                !equal(s.metadata, {
                  transportId: c.expected.transportId,
                  policyId: c.expected.policyId,
                  ruleId: c.expected.ruleId,
                  equipmentId: c.expected.equipmentId,
                  "result.policyId": c.expected.result.policyId,
                })
              )
                failures.push(c.id + ":metadata");
              for (const section of ["rows", "segments"] as const) {
                const t = c.expected.trace,
                  r = c.expected.result;
                const fields = [
                  "timestampUtc",
                  "state",
                  "transitionCount",
                  "rawReason",
                  "operatorSuppression",
                  "heldSeconds",
                ] as const;
                const rows =
                  section === "segments"
                    ? t.segments
                    : t.timestampUtc.map((_: unknown, i: number) =>
                        Object.fromEntries([
                          ...fields.map((k) => [k, t[k][i]]),
                          ...(
                            [
                              "raw",
                              "unsuppressedConfirmed",
                              "confirmed",
                            ] as const
                          ).map((k) => [k, r[k][i]]),
                          ...Object.keys(t.processedMeans)
                            .sort()
                            .map((k) => [
                              "processedMeans." + k,
                              t.processedMeans[k][i],
                            ]),
                        ]),
                      );
                const expectedFields =
                  section === "rows"
                    ? [
                        ...fields,
                        "raw",
                        "unsuppressedConfirmed",
                        "confirmed",
                        ...Object.keys(t.processedMeans)
                          .sort()
                          .map((k) => "processedMeans." + k),
                      ]
                    : [
                        ...new Set(rows.flatMap((v: object) => Object.keys(v))),
                      ].sort();
                if (
                  !equal(
                    section === "rows" ? s.rowFields : s.segmentFields,
                    expectedFields,
                  )
                )
                  failures.push(c.id + ":fields:" + section);
                if (
                  (section === "rows" ? s.rowCount : s.segmentCount) !==
                  rows.length
                )
                  failures.push(c.id + ":count");
                for (let start = 0; start < rows.length; start += 200) {
                  const view = await engine.read(s.token, section, start);
                  if (
                    view.start !== start ||
                    !equal(view.rows, rows.slice(start, start + 200))
                  )
                    failures.push(c.id + ":window:" + section + ":" + start);
                }
                if (!equal(s[section], { start: 0, rows: rows.slice(0, 200) }))
                  failures.push(c.id + ":initial:" + section);
              }
            } catch (e) {
              if ((e as { nativeJson?: string }).nativeJson !== c.nativeRaw)
                failures.push(c.id + ":" + String(e));
            }
          }
        } finally {
          engine.close();
        }
        return failures;
      },
      szvavCases,
    );
    expect(failures).toEqual([]);
  });
  test("worker guards, source Unicode refusal bytes and any-RPC-error release", async ({
    page,
  }) => {
    await load(page);
    const result = await unitarySZVAVTransport(
      page,
      async (Engine, c) => {
        const engine = new Engine(),
          failures: string[] = [];
        const evaluate = () => engine.evaluate(c.ruleId, c.request);
        const refusal = async (
          work: () => Promise<unknown>,
          code: string,
          path: string,
        ) => {
          try {
            await work();
            failures.push("admitted:" + code);
          } catch (e) {
            const x = e as { code: string; path: string };
            if (x.code !== code || x.path !== path)
              failures.push("wrong:" + code);
          }
        };
        try {
          let current = await evaluate();
          const old = current.token;
          current = await evaluate();
          await refusal(
            () => engine.read(old, "rows", 0),
            "stale_snapshot",
            "/token",
          );
          await refusal(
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
            await refusal(
              () => engine.read(current.token, "rows", index),
              "worker_transport",
              "/start",
            );
            await refusal(
              () => engine.export(current.token),
              "stale_snapshot",
              "/token",
            );
          }
          current = await evaluate();
          for (const index of [-0, 2 ** 32, Number.MAX_SAFE_INTEGER]) {
            const p = await engine.read(current.token, "rows", index);
            if (!Object.is(p.start, index) || (index > 0 && p.rows.length))
              failures.push("index:" + index);
          }
          for (const raw of [
            "\ud800",
            "\udfff",
            c.request.replaceAll("hand-sz", "\\ud800"),
          ])
            await refusal(
              () => engine.evaluate(c.ruleId, raw),
              "request_shape",
              "",
            );
          for (const id of [
            "g36.szvav.fc2",
            "g36.szvav.fc002",
            "g36.szvav.fc+2",
            "g36.fcu.fc02",
          ])
            await refusal(
              () => engine.evaluate(id, "{"),
              "unknown_rule",
              "/ruleId",
            );
          current = await evaluate();
          await engine.clear();
          await refusal(
            () => engine.export(current.token),
            "stale_snapshot",
            "/token",
          );
        } finally {
          engine.close();
        }
        return failures;
      },
      witness,
    );
    expect(result).toEqual([]);
  });
  test("mobile/200percent keyboard, all full fields and both panels remain accessible", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await load(page);
    await page.evaluate(() => {
      document.documentElement.style.fontSize = "200%";
    });
    const view = page.getByRole("region", {
      name: "Complete native SZVAV result",
      exact: true,
    });
    const tables = view.locator("table");
    await expect(tables).toHaveCount(2);
    expect(await view.locator("tbody tr").count()).toBeLessThanOrEqual(400);
    await page
      .getByRole("region", {
        name: "Native observation rows table, scroll horizontally for every field",
        exact: true,
      })
      .focus();
    await page.keyboard.press("End");
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    ).toBe(true);
    expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
    await page
      .getByRole("radio", { name: "Legacy teaching view", exact: true })
      .check();
    await expect(view).toHaveCount(0);
  });
}
