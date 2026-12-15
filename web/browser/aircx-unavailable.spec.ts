import { test, expect } from "@playwright/test";
import { readdirSync, readFileSync } from "node:fs";
const cards = readdirSync("../rules/aircx").map((folder) =>
  JSON.parse(readFileSync(`../rules/aircx/${folder}/card.yaml`, "utf8")),
);
test("promoted dedicated C6 worker validates explicit requests without canonical projection", async ({
  page,
}) => {
  expect(cards).toHaveLength(17);
  expect(
    cards.every(
      (card) =>
        card.implementations.python.status === "implemented" &&
        card.implementations.rust.status === "implemented",
    ),
  ).toBe(true);
  await page.goto(`./#rules/${cards[0].id}`);
  await expect(
    page.getByRole("region", { name: "Native C6 workspace", exact: true }),
  ).toBeVisible();
  const asset = readdirSync("dist/assets").find((name) =>
    /^aircx\.worker-.*\.js$/.test(name),
  );
  expect(asset).toBeTruthy();
  const proof = await page.evaluate(
    async ({ asset, ids }) => {
      const worker = new Worker(new URL(`./assets/${asset}`, location.href), {
        type: "module",
      });
      let id = 0;
      const call = (request: object) =>
        new Promise<{ result?: unknown; error?: unknown }>((resolve) => {
          worker.onmessage = ({ data }) => resolve(data);
          worker.postMessage({ ...request, id: ++id });
        });
      const responses = [];
      try {
        for (const conditionId of ids) {
          for (const request of [
            { type: "evaluate", requestJson: null },
            {
              type: "evaluate-csv",
              bytes: new Uint8Array([255]).buffer,
              bindingJson: "broken",
              parametersJson: "bad",
              clockKind: "utc",
              clockColumn: "bad",
            },
          ]) {
            const reply = await call({ ...request, conditionId });
            responses.push({
              conditionId,
              error: reply.error,
              hasResult: reply.result !== undefined,
            });
          }
        }
      } finally {
        worker.terminate();
      }
      return responses;
    },
    { asset, ids: cards.map((card) => card.id) },
  );
  expect(proof).toHaveLength(34);
  for (const value of proof) {
    expect(value.error).toEqual({
      code: "invalid_shape",
      path: "/request",
    });
    expect(value.hasResult).toBe(false);
  }
});
