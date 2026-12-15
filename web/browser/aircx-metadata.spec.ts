import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
const directory = resolve("../rules/aircx");
const cards = readdirSync(directory)
  .sort()
  .map((name) =>
    JSON.parse(readFileSync(resolve(directory, name, "card.yaml"), "utf8")),
  );

const maintainedCards = readdirSync(resolve("../rules"), {
  withFileTypes: true,
})
  .filter((entry) => entry.isDirectory())
  .flatMap((family) =>
    readdirSync(resolve("../rules", family.name), { withFileTypes: true })
      .filter(
        (entry) =>
          entry.isDirectory() &&
          existsSync(resolve("../rules", family.name, entry.name, "card.yaml")),
      )
      .map((entry) =>
        JSON.parse(
          readFileSync(
            resolve("../rules", family.name, entry.name, "card.yaml"),
            "utf8",
          ),
        ),
      ),
  )
  .sort((a, b) => a.id.localeCompare(b.id));

test("all17 draft native C6 pages preserve separate literal teaching outputs", async ({
  page,
}) => {
  expect(cards).toHaveLength(17);
  const errors: string[] = [];
  const workers: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("worker", (worker) => workers.push(worker.url()));
  for (const card of cards) {
    expect(card.status).toBe("draft");
    for (const [language, implementation] of Object.entries(
      card.implementations,
    ) as [string, { status: string; path: string | null }][]) {
      expect(implementation.status).toBe(
        ["python", "rust"].includes(language)
          ? "implemented"
          : "not_implemented",
      );
      if (["python", "rust"].includes(language))
        expect(implementation.path).toBeTruthy();
      else expect(implementation.path).toBeNull();
    }
    await page.goto(`./#rules/${card.id}`);
    await expect(
      page.getByRole("heading", { level: 1, name: card.title, exact: true }),
    ).toBeVisible();
    await expect(
      page.getByRole("region", {
        name: "Read-only completed-window hand example",
      }),
    ).toBeVisible();
    await expect(
      page.getByRole("heading", { name: "Try the rule", exact: true }),
    ).toHaveCount(0);
    await expect(
      page.getByRole("button", { name: "Evaluate native C6", exact: true }),
    ).toBeEnabled();
    await expect(
      page.getByRole("region", {
        name: "Actual native completed-window result",
        exact: true,
      }),
    ).toHaveCount(0);
    await expect(
      page.getByText("See this condition in the operating-state system", {
        exact: true,
      }),
    ).toHaveCount(0);
    await expect(page.getByRole("article").first()).toContainText(
      "Native Python and Rust assessment uses the separate completed-window APIs",
    );
    const selected = page.getByRole("combobox", {
      name: "Hand example",
      exact: true,
    });
    const id = await selected.inputValue();
    const downloaded = page.getByRole("link", {
      name: "Download literal expected result",
      exact: true,
    });
    const response = await page.request.get(
      (await downloaded.getAttribute("href"))!,
    );
    expect(response.ok()).toBe(true);
    const stored = await response.json();
    expect(stored).toHaveProperty("encoding", "rle-observations");
    expect(stored.envelope).toHaveProperty("completedRecords");
    expect(stored.envelope).not.toHaveProperty("raw");
    expect(stored.envelope).not.toHaveProperty("summary");
    expect(id).toBe("0");
    expect(await page.locator('a[download][href$="input.csv"]').count()).toBe(
      0,
    );
  }
  expect(workers).toHaveLength(17);
  expect(workers.every((url) => url.includes("aircx.worker"))).toBe(true);
  expect(errors).toEqual([]);
});

test("actual canonical worker redirects all17 C6 contracts before invalid input", async ({
  page,
}) => {
  let workerUrl = "";
  page.on("request", (request) => {
    if (/engine\.worker.*\.js/.test(request.url())) workerUrl = request.url();
  });
  await page.goto("./#rules/g36.mzvav.fc01");
  await expect(page.getByRole("status")).toContainText("fault seconds");
  expect(workerUrl).not.toBe("");
  const evidence = await page.evaluate(async (url) => {
    const worker = new Worker(url, { type: "module" });
    let requestId = 0;
    const call = (payload: object) =>
      new Promise<{ result?: unknown; error?: string }>((resolve) => {
        worker.onmessage = ({ data }) => resolve(data);
        worker.postMessage({ ...payload, requestId: ++requestId });
      });
    try {
      const listed = await call({ type: "list" });
      const all = listed.result as {
        id: string;
        pipeline: { aircx?: unknown };
      }[];
      const selected = all.filter((item) => item.pipeline.aircx);
      const responses = [];
      for (const card of selected)
        for (const input of [
          undefined,
          { timestampsUtc: ["not-a-clock"], columns: { bad: "text" } },
        ]) {
          const response = await call({
            type: "run",
            ruleId: card.id,
            input,
            params: { bad: true },
          });
          responses.push({ id: card.id, ...response });
        }
      return {
        catalog: all,
        ids: selected.map((item) => item.id),
        total: all.length,
        responses,
      };
    } finally {
      worker.terminate();
    }
  }, workerUrl);
  expect(evidence.ids.sort()).toEqual(cards.map((card) => card.id).sort());
  expect(maintainedCards).toHaveLength(104);
  expect(evidence.total).toBe(maintainedCards.length);
  expect(evidence.catalog.sort((a, b) => a.id.localeCompare(b.id))).toEqual(
    maintainedCards,
  );
  expect(evidence.responses).toHaveLength(34);
  for (const response of evidence.responses) {
    expect(response.error).toContain(
      "batch_only: use the dedicated completed-window C6 workspace",
    );
    expect(response.result).toBeUndefined();
  }
});

for (const id of [
  "aircx.econ.insufficient-economizing",
  "aircx.hw.no-loop-pressure-target-reset",
]) {
  test(`390px ${id} exposes readable read-only records and keyboard regions`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(`./#rules/${id}`);
    await expect(
      page.getByRole("region", {
        name: "Read-only completed-window hand example",
      }),
    ).toBeVisible();
    const region = page.getByRole("region", {
      name: "Parameter defaults and bounds",
      exact: true,
    });
    await region.focus();
    await expect(region).toBeFocused();
    await page.keyboard.press("ArrowRight");
    const diagram = page.getByRole("region", {
      name: "Completed-window collector policy diagram",
      exact: true,
    });
    await diagram.focus();
    await expect(diagram).toBeFocused();
    const nativeFont = await diagram
      .locator("svg text")
      .first()
      .evaluate((node) => parseFloat(getComputedStyle(node).fontSize));
    expect(nativeFont).toBeGreaterThanOrEqual(12);
    await page.keyboard.press("ArrowRight");
    await expect
      .poll(() => diagram.evaluate((node) => node.scrollLeft))
      .toBeGreaterThan(0);
    const evidence = page.getByRole("region", {
      name: "Completed record JSON",
      exact: true,
    });
    await evidence.focus();
    await expect(evidence).toBeFocused();
    const canScroll = await evidence.evaluate(
      (node) => node.scrollWidth > node.clientWidth,
    );
    await page.keyboard.press("ArrowRight");
    if (canScroll)
      await expect
        .poll(() => evidence.evaluate((node) => node.scrollLeft))
        .toBeGreaterThan(0);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(390);
    const audit = await new AxeBuilder({ page }).analyze();
    expect(
      audit.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact || ""),
      ),
    ).toEqual([]);
  });
}
