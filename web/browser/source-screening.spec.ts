import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const ids = [
  "ahu-ducthi",
  "ahu-satdev",
  "ahu-simul",
  "cmd-1",
  "dmp-1",
  "vlv-1",
];
for (const id of ids) {
  test(`${id} native draft uses explicit bindings and source timing`, async ({
    page,
  }) => {
    await page.goto(`/#rules/openfdd.${id}`);
    await expect(
      page.getByRole("heading", { name: "Attributed SQL screening profile" }),
    ).toBeVisible();
    const limitations = page.getByText(
      "Draft source content. Independent source/corpus review",
      { exact: false },
    );
    await expect(limitations).toContainText("Python and Rust exact batch APIs");
    await expect(limitations).toContainText(
      "SQL, R, Axon and CDL remain unavailable",
    );
    await expect(limitations).not.toContainText(
      "No native evaluator is available",
    );
    await expect(limitations).not.toContainText(
      "native implementations remain pending",
    );
    await expect(
      page
        .getByRole("region", { name: "Draft source SQL screening contract" })
        .getByText("Native availability is listed per target", {
          exact: false,
        }),
    ).toBeVisible();
    await expect(
      page.getByText("Completed forward holds label rows retrospectively", {
        exact: false,
      }),
    ).toBeVisible();
    await expect(
      page.getByText("There is no five-percent", { exact: false }),
    ).toBeVisible();
    await expect(
      page.getByText("it does not add fault time retroactively", {
        exact: false,
      }),
    ).toHaveCount(0);
    await expect(
      page.getByText("This VPACC condition", { exact: false }),
    ).toHaveCount(0);
    await expect(
      page.getByRole("heading", { name: "Try the rule", exact: true }),
    ).toBeVisible();
    await expect(
      page.getByText("Qualified Source screening example binding", {
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", {
        name: "Original SQL screening summary",
        exact: true,
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Logic", exact: true }),
    ).toBeVisible();
  });
}

for (const theme of ["light", "dark"]) {
  test(`mobile ${theme} draft has no serious accessibility findings`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/#rules/openfdd.ahu-satdev");
    await expect(
      page.getByRole("heading", { name: "Attributed SQL screening profile" }),
    ).toBeVisible();
    await page
      .getByRole("combobox", { name: "Theme", exact: true })
      .selectOption(theme);
    const result = await new AxeBuilder({ page }).analyze();
    expect(
      result.violations.filter((v) =>
        ["serious", "critical"].includes(v.impact ?? ""),
      ),
    ).toEqual([]);
  });
}

test("actual worker checks native screening configuration before malformed clocks", async ({
  page,
}) => {
  let url = "";
  page.on("worker", (worker) => {
    if (worker.url().includes("engine.worker")) url = worker.url();
  });
  await page.goto("/#rules/g36.mzvav.fc01");
  await expect(
    page.getByRole("heading", { name: "Timing example" }),
  ).toBeVisible();
  await expect.poll(() => url).not.toBe("");
  const errors = await page.evaluate(
    async ({ url, ids }) => {
      const worker = new Worker(url, { type: "module" });
      const results: string[] = [];
      for (const slug of ids) {
        for (const variant of ["bad-parameter", "missing-binding"]) {
          const result = await new Promise<string>((resolve) => {
            worker.onmessage = ({ data }) =>
              resolve(data.error || "unexpected success");
            worker.postMessage({
              requestId: 1,
              type: "run",
              ruleId: "openfdd." + slug,
              input: {
                timestamps: new Float64Array(),
                timestampsUtc: ["not UTC"],
                columns: {},
              },
              params: variant === "bad-parameter" ? { bad: true } : {},
            });
          });
          results.push(result);
        }
      }
      worker.terminate();
      return results;
    },
    { url, ids },
  );
  expect(errors).toHaveLength(12);
  expect(
    errors.every((error, index) =>
      error.includes(index % 2 === 0 ? "invalid_parameter" : "invalid_binding"),
    ),
  ).toBeTruthy();
});
