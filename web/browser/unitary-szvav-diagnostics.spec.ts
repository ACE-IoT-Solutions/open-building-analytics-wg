/** Full native transport refusals, separate from the 253 hand scientific responses. */
import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { szvavCases } from "./unitary-szvav-native-fixtures";
import {
  observeUnitarySZVAVWorker,
  unitarySZVAVTransport,
} from "./unitary-szvav-preview-client";
if (!process.env.SZVAV_DIAGNOSTICS)
  throw Error(
    "SZVAV_DIAGNOSTICS must name independent installed-Python witnesses with bytechecked direct-WASM responses",
  );
const cases = JSON.parse(readFileSync(process.env.SZVAV_DIAGNOSTICS, "utf8"))
  .records as {
  id: string;
  ruleId: string;
  request: string;
  nativeRaw: string;
}[];
test("24 supplemental original numeric lexemes/duplicate/syntax/binding native envelopes remain exact", async ({
  page,
}) => {
  const witness = szvavCases.find((c) => c.id === "fc02-healthy")!;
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
  const failures = await unitarySZVAVTransport(
    page,
    async (Engine, rows) => {
      const engine = new Engine(),
        failures: string[] = [];
      try {
        for (const c of rows) {
          const expected = JSON.parse(c.nativeRaw);
          try {
            const current = await engine.evaluate(c.ruleId, c.request),
              full = await engine.export(current.token);
            if (
              expected.error ||
              full.resultJson !== c.nativeRaw ||
              full.requestJson !== c.request
            )
              failures.push(c.id + ":wire");
          } catch (e) {
            const error = e as {
              code: string;
              path: string;
              nativeJson?: string;
              message: string;
            };
            if (
              !expected.error ||
              error.nativeJson !== c.nativeRaw ||
              error.code !== expected.error.code ||
              error.path !== expected.error.path ||
              !error.message.endsWith(expected.error.message)
            )
              failures.push(c.id + ":error");
          }
        }
      } finally {
        engine.close();
      }
      return failures;
    },
    cases,
  );
  expect(cases).toHaveLength(24);
  expect(failures).toEqual([]);
});
