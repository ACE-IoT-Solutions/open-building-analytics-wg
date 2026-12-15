import { test, expect } from "@playwright/test";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

test.use({ viewport: { width: 1440, height: 1000 } });

for (const pattern of ["constant", "alternating"] as const)
  test(`2000-sample ${pattern} APAR parameter changes update the complete chart within one frame`, async ({
    page,
  }, testInfo) => {
    const card = JSON.parse(
      readFileSync(resolve("src/data/generated/rule-apar.r25.json"), "utf8"),
    );
    const count = 2000;
    const start = Date.parse("2026-01-01T00:00:00Z");
    // Independent fixture: abs(10-0)>5 is true; abs(10-0)>15 is false.
    // Qualified supplied mode1, occupied1, unit EWMA and all delays0.
    const input = Array.from({ length: count }, (_, index) => ({
      timestamp_utc: new Date(start + index * 60000).toISOString(),
      equipment_id: "AHU-APAR",
      ahu_occupied_operation_status: "1",
      apar_operating_mode: "1",
      discharge_air_temperature:
        pattern === "alternating" && index % 2 === 0 ? "0" : "10",
      discharge_air_temperature_setpoint: "0",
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
          params: {
            occupancyDelaySeconds: 0,
            modeDelaySeconds: 0,
            ruleDelaySeconds: 0,
            smoothingWeight: 1,
            temperatureAllowance: 5,
            heatingTolerance: 0.125,
            coolingTolerance: 0.125,
            damperTolerance: 0.125,
          },
          aparBinding: card.vectors.find(
            (v: { case: { id: string } }) => v.case.id === "fault",
          ).case.aparBinding,
          pollSeconds: 60,
          basis: {
            kind: "hand-derived",
            source: "oba-original",
            derivation:
              "abs(10-0)>5 is true and abs(10-0)>15 false; alternating0/10 makes only odd rows true. All1999 exact60s links count; final row adds0.",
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
    await page.route(/\/assets\/rule-apar\.r25-[^/]+\.js$/, async (route) => {
      intercepted++;
      await route.fulfill({
        contentType: "application/javascript",
        body: `export default ${JSON.stringify(card)};`,
      });
    });
    await page.goto("/#rules/apar.r25");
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
        const slider = document.querySelector<HTMLInputElement>(
          "#temperatureAllowance",
        )!;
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
          const value = iteration % 2 === 0 ? 15 : 5;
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
                          value === 5 &&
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
    const receipt = testInfo.outputPath("apar-parameter-to-chart-latency.json");
    writeFileSync(receipt, JSON.stringify(evidence, null, 2));
    await testInfo.attach("apar-parameter-to-chart-latency.json", {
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
