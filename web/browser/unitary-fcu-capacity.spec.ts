import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { fcuCapacity } from "./unitary-fcu-capacity-fixture";
import {
  observeUnitaryFCUWorker,
  unitaryFCUTransport,
} from "./unitary-fcu-preview-client";
if (process.env.FCU_FIXTURE_KIND === "positive")
  test("100k native rows and99999 full segments match independently reviewed complete hand response", async ({
    page,
  }, info) => {
    test.setTimeout(180000);
    observeUnitaryFCUWorker(page);
    const fixture = fcuCapacity();
    const bootstrapAssets = new Set<string>();
    const boot = (request: import("@playwright/test").Request) => {
      if (
        request.method() === "GET" &&
        /(?:unitaryFCU\.worker.*\.js|oba_wasm_bg.*\.wasm)$/.test(
          new URL(request.url()).pathname,
        )
      )
        bootstrapAssets.add(request.url());
    };
    page.on("request", boot);
    await page.goto("./#rules/" + fixture.ruleId);
    // Boot normal static assets before observing caller-data ingestion for outbound requests.
    await page
      .getByLabel("Original FCU request JSON", { exact: true })
      .fill(fcuCapacity(3).requestJson);
    await page
      .getByRole("button", { name: "Evaluate native FCU", exact: true })
      .click();
    await expect(
      page.getByRole("region", {
        name: "Complete native FCU result",
        exact: true,
      }),
    ).toBeVisible();
    page.off("request", boot);
    const outbound: string[] = [],
      helperBootstrap: string[] = [];
    let helperPhase = false;
    page.on("request", (request) => {
      if (/^(blob|data):/.test(request.url())) return;
      if (
        helperPhase &&
        request.method() === "GET" &&
        bootstrapAssets.has(request.url())
      )
        helperBootstrap.push(request.url());
      else outbound.push(request.url());
    });
    await page
      .getByLabel("Local FCU JSON file", { exact: true })
      .setInputFiles({
        name: "independent-hand100k.json",
        mimeType: "application/json",
        buffer: Buffer.from(fixture.requestJson),
      });
    await expect(
      page.getByLabel("Original FCU request JSON", { exact: true }),
    ).toHaveValue(fixture.requestJson);
    await page
      .getByRole("button", { name: "Evaluate native FCU", exact: true })
      .click();
    const result = page.getByRole("region", {
      name: "Complete native FCU result",
      exact: true,
    });
    const rows = result.getByRole("region", {
      name: "Native observation rows",
      exact: true,
    });
    const segments = result.getByRole("region", {
      name: "Native held segments",
      exact: true,
    });
    await expect(rows.locator("tbody tr")).toHaveCount(200, { timeout: 60000 });
    await expect(segments.locator("tbody tr")).toHaveCount(200);
    for (const [region, index] of [
      [rows, 99999],
      [segments, 99998],
    ] as const) {
      await region
        .getByLabel("Original native record index", { exact: true })
        .fill(String(index));
      await region
        .getByLabel("Original native record index", { exact: true })
        .press("Tab");
      await expect(region.locator("tbody tr")).toHaveCount(1);
      await expect(region.locator("tbody tr").first()).toHaveAttribute(
        "data-native-index",
        String(index),
      );
    }
    const downloads: import("@playwright/test").Download[] = [];
    page.on("download", (download) => downloads.push(download));
    await page
      .getByRole("button", {
        name: "Download original request and exact native response",
        exact: true,
      })
      .click();
    await expect.poll(() => downloads.length).toBe(2);
    for (const download of downloads) {
      const text = readFileSync((await download.path())!, "utf8");
      if (download.suggestedFilename().includes("original-request"))
        expect(text).toBe(fixture.requestJson);
      else expect(JSON.parse(text)).toEqual(fixture.expected);
    }
    expect(outbound).toEqual([]); // Actual UI data ingestion and full exports cause no network.
    if (process.env.FCU_TARGETED_CAPACITY === "1") {
      await page
        .getByRole("button", { name: "Clear FCU session", exact: true })
        .click();
      await expect(result).toHaveCount(0);
      await info.attach("targeted-new-wasm-capacity", {
        body: JSON.stringify({
          fullHandResponse: true,
          rows: 100000,
          segments: 99999,
          outboundRequests: 0,
          lastDomRecords: true,
          pagingScope:
            "Previously verified 500+500 traversal unchanged; not repeated",
        }),
        contentType: "application/json",
      });
      return;
    }
    helperPhase = true; // A second independent protocol client boots the same actual assets.
    const windowEvidence = await unitaryFCUTransport(
      page,
      async (Engine, request) => {
        const engine = new Engine();
        const snapshot = await engine.evaluate(
          request.ruleId,
          request.requestJson,
        );
        let rowViews = 0,
          segmentViews = 0;
        for (let start = 0; start < 100000; start += 200) {
          const rows = await engine.read(snapshot.token, "rows", start);
          if (
            rows.start !== start ||
            rows.rows.length !== Math.min(200, 100000 - start)
          )
            throw new Error("Incomplete original row window");
          for (const [offset, row] of rows.rows.entries()) {
            if (
              row.timestampUtc !==
                new Date((start + offset) * 60000)
                  .toISOString()
                  .replace("Z", "000Z") ||
              Object.keys(row).length !== 10
            )
              throw new Error("Original row or native field omitted");
          }
          rowViews++;
          if (start < 99999) {
            const segments = await engine.read(
              snapshot.token,
              "segments",
              start,
            );
            if (segments.rows.length !== Math.min(200, 99999 - start))
              throw new Error("Incomplete segment window");
            for (const [offset, row] of segments.rows.entries())
              if (
                row.sourceRow !== start + offset ||
                Object.keys(row).length !== 13
              )
                throw new Error("Original segment or field omitted");
            segmentViews++;
          }
        }
        engine.close();
        return {
          rowViews,
          segmentViews,
          rowCount: snapshot.rowCount,
          segmentCount: snapshot.segmentCount,
        };
      },
      { ruleId: fixture.ruleId, requestJson: fixture.requestJson },
    );
    expect(windowEvidence).toEqual({
      rowViews: 500,
      segmentViews: 500,
      rowCount: 100000,
      segmentCount: 99999,
    });
    expect(outbound).toEqual([]);
    await page
      .getByRole("button", { name: "Clear FCU session", exact: true })
      .click();
    await expect(result).toHaveCount(0);
    await info.attach("capacity", {
      body: JSON.stringify({
        ...windowEvidence,
        outboundRequests: outbound.length,
        helperBootstrapRequests: helperBootstrap,
        fullResponseEqualsHand: true,
      }),
      contentType: "application/json",
    });
  });
