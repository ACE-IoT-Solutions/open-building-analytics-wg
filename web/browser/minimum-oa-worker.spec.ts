/* eslint-disable @typescript-eslint/no-explicit-any -- Captured wire ledgers retain unprojected native and host protocol shapes. */
/** Actual production worker and frozen full envelopes; no scientific JS calculations. */
import { test, expect } from "@playwright/test";
import assert from "node:assert/strict";
import { writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { cases, publicCases, profile, rule } from "./minimum-oa-fixtures";
const output = process.env.OA_BROWSER_PROOF!;
test("original101 plus NUL5 through both actual worker ingress routes with full exports", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const Original = window.Worker;
    (window as any).__oaWorkerUrls = [];
    window.Worker = class extends Original {
      constructor(url: string | URL, options?: WorkerOptions) {
        super(url, options);
        (window as any).__oaWorkerUrls.push(String(url));
      }
    };
  });
  await page.goto("./#rules/" + rule);
  await page
    .getByRole("button", { name: "Load 101 original hand cases", exact: true })
    .click();
  await expect(
    page
      .getByRole("combobox", { name: "Original case", exact: true })
      .locator("option"),
  ).toHaveCount(102);
  const rows = await page.evaluate(
    async ({ inputs, profile, rule }) => {
      const url = (window as any).__oaWorkerUrls.find((u: string) =>
        u.includes("minimumOA"),
      );
      if (!url) throw Error("Actual production OA worker URL absent");
      const worker = new Worker(url, { type: "module" });
      let id = 0;
      const call = (command: any) =>
        new Promise<any>((resolve, reject) => {
          const n = ++id;
          const listener = (e: MessageEvent) => {
            if (e.data.id === n) {
              worker.removeEventListener("message", listener);
              resolve(e.data);
            }
          };
          worker.addEventListener("message", listener);
          worker.postMessage({ ...command, id: n });
          worker.addEventListener("error", reject, { once: true });
        });
      const records: any[] = [];
      try {
        const boot = await call({
          type: "boot",
          ruleId: rule,
          profileId: profile,
        });
        if (boot.error) throw Error(JSON.stringify(boot));
        for (const row of inputs)
          for (const ingress of ["bytes", "string"]) {
            const result = await call({
              type: "evaluate",
              ruleId: rule,
              profileId: profile,
              request:
                ingress === "bytes" ? new Uint8Array(row.bytes) : row.request,
            });
            const exported = await call({
              type: "export",
              token: result.result?.token,
            });
            records.push({
              id: row.id,
              ingress,
              result,
              exported: {
                ...exported,
                result: exported.result
                  ? {
                      ...exported.result,
                      request:
                        typeof exported.result.request === "string"
                          ? exported.result.request
                          : [...exported.result.request],
                    }
                  : undefined,
              },
            });
          }
        // Every RPC error clears actual retained token, including stale reads.
        const good = await call({
          type: "evaluate",
          ruleId: rule,
          profileId: profile,
          request: inputs[0].request,
        });
        const wrongProfile = await call({
          type: "evaluate",
          ruleId: rule,
          profileId: "unknown-profile",
          request: "bad",
        });
        const staleAfterError = await call({
          type: "export",
          token: good.result.token,
        });
        const wrongRule = await call({
          type: "evaluate",
          ruleId: "openfdd.oa-01",
          profileId: profile,
          request: "bad",
        });
        const fresh = await call({
          type: "evaluate",
          ruleId: rule,
          profileId: profile,
          request: inputs[0].request,
        });
        await call({ type: "clear" });
        const staleAfterClear = await call({
          type: "export",
          token: fresh.result.token,
        });
        return {
          records,
          wrongProfile,
          staleAfterError,
          wrongRule,
          staleAfterClear,
          url,
        };
      } finally {
        worker.terminate();
      }
    },
    { inputs: [...cases, ...publicCases], profile, rule },
  );
  mkdirSync(output, { recursive: true });
  writeFileSync(
    join(output, "worker-all212.json"),
    JSON.stringify(rows, null, 2) + "\n",
  );
  expect(rows.records).toHaveLength(212);
  for (const row of rows.records) {
    const original = [...cases, ...publicCases].find(
      (r: any) => r.id === row.id,
    )!;
    assert(!row.result.error);
    assert.deepStrictEqual(
      JSON.parse(row.result.result.resultJson),
      original.expected,
    );
    assert.equal(row.exported.result.resultJson, row.result.result.resultJson);
    assert.deepStrictEqual(
      row.exported.result.request,
      row.ingress === "bytes" ? original.bytes : original.request,
    );
  }
  expect(rows.wrongProfile.error.code).toBe("rpc_profile");
  expect(rows.staleAfterError.error.code).toBe("stale_snapshot");
  expect(rows.wrongRule.error.code).toBe("rule_identity");
  expect(rows.staleAfterClear.error.code).toBe("stale_snapshot");
});
