import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { c6Cards, c6Cases } from "./aircx-native-fixtures";
import { exactJson } from "../src/lib/aircx/transport";
const authority = JSON.parse(
  readFileSync(
    "../docs/evidence/aircx-csv-config-priority/hand-controls.json",
    "utf8",
  ),
);
const fragment = JSON.parse(
  readFileSync(
    "../docs/evidence/aircx-csv-config-priority/_generated/fragment-hand-control.json",
    "utf8",
  ),
);
const controls = [
  ...authority.controls,
  {
    id: "standalone-binding-framing",
    ...fragment,
    expected: fragment.expectedError,
  },
  {
    id: "standalone-parameter-framing",
    parametersJson: '{},"parameters":{}',
    csv: "clock,equipment_id\n0",
    clockColumn: "",
    clockKind: "",
    expected: { code: "invalid_shape", path: "/request" },
  },
];
test("native configuration precedes malformed CSV and missing clock selection", async ({
  page,
}) => {
  const conditionId = authority.conditionId;
  const card = c6Cards.find((item) => item.id === conditionId)!;
  const sample = c6Cases().find(
    (item) =>
      item.conditionId === conditionId && item.id === card.workedExample,
  )!;
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("aircx.worker")) url = worker.url();
  });
  await page.goto(`./#rules/${conditionId}`);
  await expect(
    page.getByRole("button", { name: "Evaluate native C6", exact: true }),
  ).toBeEnabled();
  const responses = await page.evaluate(
    async ({ url, conditionId, binding, controls }) => {
      const worker = new Worker(url, { type: "module" });
      let id = 0;
      const call = (request: object) =>
        new Promise<{
          error?: { code: string; path: string; message?: string };
          result?: unknown;
        }>((resolve) => {
          worker.onmessage = ({ data }) => resolve(data);
          worker.postMessage({ ...request, id: ++id });
        });
      const output = [];
      try {
        for (const control of controls) {
          const response = await call({
            type: "evaluate-csv",
            conditionId,
            bindingJson:
              control.bindingJson ??
              JSON.stringify({ ...binding, ...control.binding }),
            parametersJson:
              control.parametersJson ??
              JSON.stringify(control.parameters ?? {}),
            bytes: new TextEncoder().encode(control.csv).buffer,
            clockColumn: control.clockColumn,
            clockKind: control.clockKind,
          });
          output.push({ id: control.id, ...response });
        }
      } finally {
        worker.terminate();
      }
      return output;
    },
    {
      url,
      conditionId,
      binding: JSON.parse(exactJson(sample.definition.binding)),
      controls,
    },
  );
  expect(responses).toHaveLength(9);
  for (let index = 0; index < responses.length; index++) {
    const actual = responses[index];
    expect(actual.error).toMatchObject(controls[index].expected);
    expect(actual.result).toBeUndefined();
    if (actual.id === "valid-config-short-csv")
      expect(actual.error?.message).toContain("row width");
  }
});
