import { expect, test } from "@playwright/test";
import { mkdirSync, writeFileSync } from "node:fs";
import { positive } from "./economizer-preview-client";
import { cards, cohort } from "./economizer-w3-fixtures";

test("parameter reevaluation reuses all200 input nodes and transports fresh native marks atomically", async ({
  page,
}) => {
  test.skip(!positive, "Explicit negative artifact mode");
  const fixture = cohort(cards[1], 2000, "alternating");
  await page.goto("./#rules/openfdd.econ-2");
  await expect(
    page.getByRole("button", {
      name: "Evaluate native economizer",
      exact: true,
    }),
  ).toBeEnabled();
  await page
    .getByLabel("Explicit economizer binding JSON", { exact: true })
    .fill(fixture.bindingJson);
  await page
    .getByLabel("Parameter overrides JSON", { exact: true })
    .fill(fixture.paramsJson);
  await page
    .getByLabel("UTC calendar timestamp column", { exact: true })
    .fill("timestamp_utc");
  await page
    .getByLabel("Equipment identity column (optional)", { exact: true })
    .fill("equipment_id");
  await page.getByLabel("History CSV", { exact: true }).setInputFiles({
    name: "native-2000.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(fixture.csv),
  });
  await page
    .getByRole("button", { name: "Evaluate native economizer", exact: true })
    .click();
  const view = page.getByRole("region", {
    name: "Observation-index native result view",
    exact: true,
  });
  await expect(view).toHaveAttribute("data-view-index", "0");
  const evidence = await page.evaluate(async () => {
    const root = document.querySelector("#economizer-workspace")!,
      view = root.querySelector(
        '[aria-label="Observation-index native result view"]',
      )!;
    const svg = view.querySelector("svg")!,
      dots = [...view.querySelectorAll("[data-input-index]")],
      raw = [...view.querySelectorAll("[data-raw-index]")];
    let removedCircles = 0,
      windowRequests = 0,
      parameterRequests = 0,
      invalidationsWithoutMarks = 0;
    const observer = new MutationObserver((records) => {
      for (const record of records)
        for (const node of record.removedNodes)
          if (node instanceof Element)
            removedCircles +=
              (node.matches("circle") ? 1 : 0) +
              node.querySelectorAll("circle").length;
    });
    observer.observe(root, { subtree: true, childList: true });
    const original = Worker.prototype.postMessage;
    Worker.prototype.postMessage = function (
      message: unknown,
      options?: Transferable[] | StructuredSerializeOptions,
    ) {
      if (message && typeof message === "object" && "type" in message) {
        if (message.type === "window") windowRequests++;
        if (message.type === "parameters") parameterRequests++;
      }
      Reflect.apply(original, this, [message, options]);
    };
    const control = document.querySelector<HTMLInputElement>(
      "#econ-parameter-econ2_damper",
    )!;
    for (const value of [44, 42, 44, 42]) {
      const prior = root
        .querySelector('[aria-label="Observation-index native result view"]')
        ?.getAttribute("data-token");
      control.value = String(value);
      control.dispatchEvent(new Event("input", { bubbles: true }));
      await Promise.resolve();
      if (
        !root.querySelector("[data-view-index]") &&
        root.querySelectorAll("[data-raw-index],[data-confirmed-index]")
          .length === 0 &&
        (root.querySelector("button[disabled]") ||
          root.querySelector("fieldset[disabled]"))
      )
        invalidationsWithoutMarks++;
      await new Promise<void>((resolve, reject) => {
        const timeout = setTimeout(() => {
          watcher.disconnect();
          reject(new Error("Fresh complete native marks did not arrive"));
        }, 5000);
        const watcher = new MutationObserver(() => {
          const current = root.querySelector(
            '[aria-label="Observation-index native result view"]',
          );
          if (
            current?.getAttribute("data-token") &&
            current.getAttribute("data-token") !== prior &&
            current.getAttribute("data-view-index") === "0"
          ) {
            watcher.disconnect();
            clearTimeout(timeout);
            resolve();
          }
        });
        watcher.observe(root, {
          attributes: true,
          subtree: true,
          childList: true,
        });
      });
      const marks = [
        ...root.querySelectorAll(
          '[aria-label="Observation-index native result view"] [data-raw-index]',
        ),
      ];
      if (
        marks.length !== 200 ||
        marks.some(
          (node, index) =>
            node.getAttribute("data-value") !==
            String(value === 42 && index % 2 === 1),
        )
      )
        throw new Error(
          "Current native Boolean marks mismatch known source comparison",
        );
    }
    observer.disconnect();
    Worker.prototype.postMessage = original;
    const active = root.querySelector(
      '[aria-label="Observation-index native result view"]',
    )!;
    return {
      inputNodes: dots.length,
      allInputNodesReused: dots.every(
        (node, index) =>
          node === active.querySelectorAll("[data-input-index]")[index],
      ),
      allRawNodesReused: raw.every(
        (node, index) =>
          node === active.querySelectorAll("[data-raw-index]")[index],
      ),
      sameView:
        view ===
        root.querySelector(
          '[aria-label="Observation-index native result view"]',
        ),
      sameSvg: svg === active.querySelector("svg"),
      removedCircles,
      windowRequests,
      parameterRequests,
      invalidationsWithoutMarks,
    };
  });
  mkdirSync("test-results/economizer-render", { recursive: true });
  writeFileSync(
    "test-results/economizer-render/lifecycle.json",
    JSON.stringify(evidence, null, 2),
  );
  expect(evidence).toEqual({
    inputNodes: 200,
    allInputNodesReused: true,
    allRawNodesReused: true,
    sameView: true,
    sameSvg: true,
    removedCircles: 0,
    windowRequests: 0,
    parameterRequests: 4,
    invalidationsWithoutMarks: 4,
  });
  await page
    .getByLabel("Equipment identity column (optional)", { exact: true })
    .fill("changed-identity");
  await expect(view).toBeHidden();
  await expect(
    page.getByRole("button", { name: "Download exact native result JSON" }),
  ).toBeDisabled();
});
