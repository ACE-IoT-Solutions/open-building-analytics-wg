import { test, expect } from "@playwright/test";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

test.use({ viewport: { width: 1440, height: 1000 } });

for (const pattern of ["constant", "alternating"] as const)
  test(`2000-sample ${pattern} slider changes update the complete chart within one frame`, async ({
    page,
  }, testInfo) => {
    const card = JSON.parse(
      readFileSync(
        resolve("src/data/generated/rule-g36.mzvav.fc01.json"),
        "utf8",
      ),
    );
    const count = 2000;
    const start = Date.parse("2026-01-01T00:00:00Z");
    // Independent fixture: 200 < 250-25 is true; 200 < 250-55 is false.
    // Fan100 >=99-5, known run proof, old mode timestamp, averaging/confirmation0.
    const input = Array.from({ length: count }, (_, index) => ({
      timestamp_utc: new Date(start + index * 60000).toISOString(),
      discharge_air_static_pressure: "200",
      discharge_air_static_pressure_setpoint: "250",
      supply_fan_speed_command:
        pattern === "alternating" && index % 2 === 0 ? "90" : "100",
      supply_fan_operating_status: "1",
      zone_group_mode_last_changed_at: "0",
    }));
    card.workedExample = `ui-latency-2000-${pattern}`;
    const defaultFault = Array.from(
      { length: count },
      (_, index) => pattern === "constant" || index % 2 === 1,
    );
    const faultSeconds = pattern === "constant" ? 119940 : 59940;
    card.vectors = [
      {
        case: {
          id: card.workedExample,
          title: "2000 held samples",
          kind: "fault",
          params: { smoothingSeconds: 0, confirmationSeconds: 0 },
          pollSeconds: 60,
          basis: {
            kind: "hand-derived",
            source: "oba-original",
            derivation:
              "200<225 at25Pa allowance; 200<195 is false at55Pa allowance. All1999 intervals last60s; final sample holds no time.",
          },
          tolerance: { absoluteSeconds: 0 },
        },
        input,
        expected: {
          raw: defaultFault,
          confirmed: defaultFault,
          summary: {
            status: "fault",
            reason: null,
            faultSeconds,
            coveredSeconds: 119940,
            activeSeconds: 119940,
          },
        },
      },
    ];
    let intercepted = 0;
    await page.route(
      /\/assets\/rule-g36\.mzvav\.fc01-[^/]+\.js$/,
      async (route) => {
        intercepted++;
        await route.fulfill({
          contentType: "application/javascript",
          body: `export default ${JSON.stringify(card)};`,
        });
      },
    );
    await page.goto("/#rules/g36.mzvav.fc01");
    await expect(page.getByRole("status")).toContainText(
      `${faultSeconds} fault seconds`,
    );
    expect(intercepted).toBe(1);
    const chart = page.getByRole("img", {
      name: /held-forward trend and raw and confirmed fault bands/,
    });
    await chart.scrollIntoViewIfNeeded();
    const evidence = await page.evaluate(
      async ({ pattern }) => {
        const slider =
          document.querySelector<HTMLInputElement>("#pressureError")!;
        const svg = document.querySelector<SVGSVGElement>(
          'svg[aria-label*="held-forward trend and raw and confirmed fault bands"]',
        )!;
        const measured: number[] = [];
        const mutations: number[] = [];
        const geometry = () =>
          Array.from(svg.querySelectorAll("path[data-band]")).flatMap(
            (element) => {
              const d = element.getAttribute("d")!;
              const matches = Array.from(
                d.matchAll(
                  /M([-\d.e+]+),([-\d.e+]+)h([-\d.e+]+)v25h([-\d.e+]+)Z/g,
                ),
              );
              if (matches.map((match) => match[0]).join("") !== d)
                throw new Error("Unparsed band geometry");
              return matches.map((match) => {
                if (Math.abs(Number(match[3]) + Number(match[4])) > 1e-6)
                  throw new Error("Band path is not closed");
                return {
                  x: Number(match[1]),
                  y: Number(match[2]),
                  width: Number(match[3]),
                  fill: element.getAttribute("fill"),
                };
              });
            },
          );
        const bandNodes = svg.querySelectorAll("path[data-band]").length;
        let maximumSegments = 0;
        for (let iteration = 0; iteration < 20; iteration++) {
          const value = iteration % 2 === 0 ? 55 : 25;
          const sample = await new Promise<{ ms: number; mutations: number }>(
            (resolve, reject) => {
              requestAnimationFrame(() => {
                let changes = 0;
                const started = performance.now();
                const timeout = setTimeout(() => {
                  observer.disconnect();
                  reject(new Error("Fault-band DOM update timed out"));
                }, 2000);
                const observer = new MutationObserver((records) => {
                  changes += records.length;
                  // Capture observer entry time, then synchronously validate the complete DOM state.
                  // No other task can change the DOM during this validation.
                  const ended = performance.now();
                  const rectangles = geometry();
                  const complete = [200, 240].every((y) => {
                    const row = rectangles
                      .filter((rectangle) => rectangle.y === y)
                      .sort((a, b) => a.x - b.x);
                    let cursor = 0;
                    for (const rectangle of row) {
                      const left = ((rectangle.x - 80) * 1999) / 690;
                      const right = left + (rectangle.width * 1999) / 690;
                      const first = Math.round(left),
                        last = Math.round(right);
                      if (
                        Math.abs(left - first) > 1e-6 ||
                        Math.abs(right - last) > 1e-6 ||
                        first !== cursor ||
                        last <= first
                      )
                        return false;
                      for (let index = first; index < last; index++) {
                        const fault =
                          value === 25 &&
                          (pattern === "constant" || index % 2 === 1);
                        if (rectangle.fill !== (fault ? "#f6511d" : "#4a9470"))
                          return false;
                      }
                      cursor = last;
                    }
                    return cursor === 1999;
                  });
                  if (!complete) return;
                  observer.disconnect();
                  clearTimeout(timeout);
                  maximumSegments = Math.max(
                    maximumSegments,
                    rectangles.length,
                  );
                  resolve({ ms: ended - started, mutations: changes });
                });
                observer.observe(svg, {
                  subtree: true,
                  attributes: true,
                  attributeFilter: ["fill", "d", "x", "width"],
                  childList: true,
                });
                slider.value = String(value);
                slider.dispatchEvent(new Event("input", { bubbles: true }));
              });
            },
          );
          if (iteration >= 5) {
            measured.push(sample.ms);
            mutations.push(sample.mutations);
          }
        }
        const widths = [200, 240].map((y) =>
          geometry()
            .filter((segment) => segment.y === y)
            .reduce((sum, segment) => sum + segment.width, 0),
        );
        const sorted = [...measured].sort((a, b) => a - b);
        return {
          measured,
          mutations,
          median: sorted[Math.floor(sorted.length / 2)],
          p95: sorted[Math.ceil(sorted.length * 0.95) - 1],
          bandNodes,
          maximumSegments,
          widths,
          warmups: 5,
          timedChanges: measured.length,
        };
      },
      { pattern },
    );
    const receipt = testInfo.outputPath("slider-to-chart-latency.json");
    writeFileSync(receipt, JSON.stringify(evidence, null, 2));
    await testInfo.attach("slider-to-chart-latency.json", {
      path: receipt,
      contentType: "application/json",
    });
    console.log(
      `Slider->chart DOM: median ${evidence.median.toFixed(2)}ms p95 ${evidence.p95.toFixed(2)}ms; ${evidence.bandNodes} band paths / ${evidence.maximumSegments} exact segments`,
    );
    expect(evidence.timedChanges).toBe(15);
    expect(evidence.bandNodes).toBe(6);
    expect(evidence.maximumSegments).toBe(3998);
    for (const width of evidence.widths) expect(width).toBeCloseTo(690, 6);
    expect(evidence.p95).toBeLessThan(16.7);
  });

test("color-grouped paths retain exact oversized-gap boundaries", async ({
  page,
}) => {
  for (const [family, directory, id] of [
    ["g36.mzvav", "fc01", "g36.mzvav.fc01"],
    ["g36.mzvav", "fc04", "g36.mzvav.fc04"],
    ["oba", "sensor-flatline", "oba.sensor.flatline"],
  ]) {
    const root = resolve("..", "rules", family, directory);
    const card = JSON.parse(readFileSync(resolve(root, "card.yaml"), "utf8"));
    const info = JSON.parse(
      readFileSync(resolve(root, "vectors/gap/case.json"), "utf8"),
    );
    const expected = JSON.parse(
      readFileSync(resolve(root, "vectors/gap/expected.json"), "utf8"),
    );
    const timestamps = readFileSync(
      resolve(root, "vectors/gap/input.csv"),
      "utf8",
    )
      .trim()
      .split(/\r?\n/)
      .slice(1)
      .map((row) => Date.parse(row.split(",")[0]) / 1000);
    const maxGap =
      info.params.maxGapSeconds ??
      card.parameters.find(
        (parameter: { name: string }) => parameter.name === "maxGapSeconds",
      ).default;
    await page.goto(`/#rules/${id}`);
    await page
      .getByRole("combobox", { name: "Example", exact: true })
      .selectOption("gap");
    await expect(page.getByRole("status")).toContainText(
      `${expected.summary.faultSeconds} fault seconds`,
    );
    const chart = page.getByRole("img", {
      name: /held-forward trend and raw and confirmed fault bands/,
    });
    const rectangles = await chart
      .locator('path[data-band][fill="#777"]')
      .evaluateAll((elements) =>
        elements.flatMap((element) =>
          Array.from(
            element
              .getAttribute("d")!
              .matchAll(
                /M([-\d.e+]+),([-\d.e+]+)h([-\d.e+]+)v25h([-\d.e+]+)Z/g,
              ),
            (match) => ({
              x: Number(match[1]),
              y: Number(match[2]),
              width: Number(match[3]),
            }),
          ),
        ),
      );
    const duration = timestamps.at(-1)! - timestamps[0];
    let gaps = 0;
    for (let index = 0; index + 1 < timestamps.length; index++) {
      if (timestamps[index + 1] - timestamps[index] <= maxGap) continue;
      gaps++;
      const x = 80 + (690 * (timestamps[index] - timestamps[0])) / duration;
      const width =
        (690 * (timestamps[index + 1] - timestamps[index])) / duration;
      for (const y of [200, 240])
        expect(
          rectangles.some(
            (rectangle) =>
              rectangle.y === y &&
              Math.abs(rectangle.x - x) < 1e-6 &&
              Math.abs(rectangle.width - width) < 1e-6,
          ),
        ).toBe(true);
    }
    expect(gaps).toBeGreaterThan(0);
  }
});

test("band geometry invalidates on equal-length shifted control events and changed gap limits", async ({
  page,
}) => {
  await page.goto("/#rules/g36.mzvav.fc01");
  await page
    .getByRole("combobox", { name: "Example", exact: true })
    .selectOption("sparse-mode-expiry");
  const chart = page.getByRole("img", {
    name: /held-forward trend and raw and confirmed fault bands/,
  });
  const geometry = () =>
    chart
      .locator("path[data-band]")
      .evaluateAll((paths) =>
        paths
          .flatMap((path) =>
            Array.from(
              path
                .getAttribute("d")!
                .matchAll(
                  /M([-\d.e+]+),([-\d.e+]+)h([-\d.e+]+)v25h([-\d.e+]+)Z/g,
                ),
              (segment) => ({
                x: Number(Number(segment[1]).toFixed(6)),
                y: Number(segment[2]),
                width: Number(Number(segment[3]).toFixed(6)),
                fill: path.getAttribute("fill"),
              }),
            ),
          )
          .sort((a, b) => a.y - b.y || a.x - b.x),
      );
  const expected = (grayWidth: number) =>
    [200, 240].flatMap((y) => [
      { x: 80, y, width: grayWidth, fill: "#777" },
      { x: 80 + grayWidth, y, width: 690 - grayWidth, fill: "#f6511d" },
    ]);
  await expect(page.getByRole("status")).toContainText("180 fault seconds");
  await expect.poll(geometry).toEqual(expected(276));
  // Both timelines contain three timestamps, but the interior event shifts120 ->60.
  await page.locator("#modeDelaySeconds").fill("120");
  await expect(page.getByRole("status")).toContainText("240 fault seconds");
  await expect.poll(geometry).toEqual(expected(138));
  // A300-second original gap now exceeds100s: no synthetic event may cross it.
  await page.locator("#maxGapSeconds").fill("100");
  await expect(page.getByRole("status")).toContainText("0 fault seconds");
  await expect
    .poll(geometry)
    .toEqual([200, 240].map((y) => ({ x: 80, y, width: 690, fill: "#777" })));
});
