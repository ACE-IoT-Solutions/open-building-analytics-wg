import { createRequire } from "node:module";
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
const root = process.cwd();
const output =
  process.env.OBA_PUBLIC_RECEIPT_DIR ||
  fileURLToPath(new URL(".", import.meta.url));
const { chromium } = createRequire(join(root, "web/package.json"))(
  "@playwright/test",
);
const base = "https://ace-iot-solutions.github.io/open-building-analytics-wg/";
const mr = await fetch(base + "conformance.json");
assert.equal(mr.status, 200);
const matrix = await mr.json();
assert.ok(process.env.OBA_EXPECTED_COMMIT);
assert.equal(matrix.buildCommit, process.env.OBA_EXPECTED_COMMIT);
assert.equal(matrix.rules.length,59);
const apar=matrix.rules.filter(r=>r.id.startsWith("apar."));assert.equal(apar.length,28);for(const row of apar)for(const language of ["python","rust","sql","r","axon","cdl"])assert.equal(row.languages[language].status,"not implemented");
const canonical = matrix.rules.filter(r=>r.id.startsWith("g36.mzvav.") || r.id === "oba.sensor.flatline");
assert.equal(canonical.length, 16);
const sources = matrix.rules.filter((r) => r.id.startsWith("openfdd."));
assert.equal(sources.length, 15);
for (const r of sources) {
  for (const lang of ["python", "rust", "sql", "r", "axon"])
    assert.equal(r.languages[lang].status, "verified");
  assert.equal(r.languages.cdl.status, "not expressible");
}
for (const r of canonical)
  for (const lang of ["python", "rust", "sql", "r", "axon", "cdl"])
    assert.equal(r.languages[lang].status, "verified");
const { vectors, downloads } = JSON.parse(
  readFileSync(new URL("./canonical-fixtures.json", import.meta.url), "utf8"),
);
const browser = await chromium.launch();
try {
  const page = await browser.newPage({
      viewport: { width: 1440, height: 1000 },
    }),
    errors = [],
    pages = [];
  let workerUrl = "";
  await page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
  let cdlCopies = 0;
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("request", (r) => {
    if (/engine\.worker.*\.js/.test(r.url())) workerUrl = r.url();
  });
  for (const id of [
    "g36.mzvav.fc01",
    "g36.mzvav.fc02",
    "g36.mzvav.fc03",
    "g36.mzvav.fc04",
    "g36.mzvav.fc05",
    "g36.mzvav.fc06",
    "g36.mzvav.fc07",
    "g36.mzvav.fc08",
    "g36.mzvav.fc09",
    "g36.mzvav.fc10",
    "g36.mzvav.fc11",
    "g36.mzvav.fc12",
    "g36.mzvav.fc13",
    "g36.mzvav.fc14",
    "g36.mzvav.fc15",
    "oba.sensor.flatline",
  ]) {
    await page.goto("about:blank");
    const response = await page.goto(base + "#rules/" + id);
    assert.equal(response.status(), 200);
    await page.getByRole("heading", { level: 1 }).waitFor();
    await page.waitForFunction(() =>
      document
        .querySelector('[role="status"]')
        ?.textContent?.includes("fault seconds"),
    );
    assert.equal(await page.getByRole("alert").count(), 0);
    pages.push({
      id,
      title: await page.getByRole("heading", { level: 1 }).innerText(),
      summary: await page.getByRole("status").innerText(),
    });
    await page.getByRole("tab", { name: "cdl", exact: true }).click();
    assert.ok(
      (await page.getByRole("tabpanel").innerText()).includes("verified"),
    );
    await page.getByText(/JSON preview:/).waitFor();
    assert.ok((await page.locator("#code-panel .line").count()) <= 200);
    await page.getByRole("button", { name: "Copy code", exact: true }).click();
    const folder =
      id === "oba.sensor.flatline"
        ? "oba/sensor-flatline"
        : "g36.mzvav/" + id.split(".").at(-1);
    const card = JSON.parse(
      readFileSync(join(root, "rules", folder, "card.yaml"), "utf8"),
    );
    assert.equal(
      await page.evaluate(() => navigator.clipboard.readText()),
      execFileSync(
        "git",
        [
          "show",
          process.env.OBA_EXPECTED_COMMIT + ":" + card.implementations.cdl.path,
        ],
        { cwd: root, encoding: "utf8", maxBuffer: 10000000 },
      ),
    );
    cdlCopies++;
  }
  assert.ok(workerUrl.startsWith(base));
  const { results: outputs } = await page.evaluate(
    async ({ url, cases }) => {
      const worker = new Worker(url, { type: "module" }),
        results = [];
      for (let i = 0; i < cases.length; i++) {
        const c = cases[i],
          out = await new Promise((resolve, reject) => {
            worker.onmessage = ({ data }) =>
              data.error ? reject(new Error(data.error)) : resolve(data.result);
            worker.onerror = (e) => reject(new Error(e.message));
            worker.postMessage({
              type: "run",
              requestId: i,
              ruleId: c.ruleId,
              params: c.params,
              input: {
                timestamps: Float64Array.from(c.timestamps),
                columns: Object.fromEntries(
                  Object.entries(c.columns).map(([name, v]) => [
                    name,
                    Float64Array.from(v.map((x) => x ?? NaN)),
                  ]),
                ),
              },
            });
          });
        const decode = (v) => Array.from(v, (x) => (x < 0 ? null : Boolean(x)));
        results.push({
          raw: decode(out.raw),
          confirmed: decode(out.confirmed),
          summary: out.summary,
        });
      }
      worker.terminate();
      return { results };
    },
    { url: workerUrl, cases: vectors },
  );
  for (let i = 0; i < vectors.length; i++)
    assert.deepEqual(
      outputs[i],
      vectors[i].expected,
      vectors[i].ruleId + "/" + vectors[i].caseId,
    );
  await page.goto(base + "#rules/g36.mzvav.fc01");
  await page.getByLabel("Example").selectOption("boundary-pressure");
  await page.waitForFunction(() =>
    document
      .querySelector('[role="status"]')
      ?.textContent?.trim()
      .startsWith("pass"),
  );
  await page.locator("#pressureError").fill("0");
  await page.waitForFunction(() =>
    document
      .querySelector('[role="status"]')
      ?.textContent?.trim()
      .startsWith("fault"),
  );
  for (const { id, base64 } of downloads) {
    const r = await fetch(base + "vectors/" + id + "/fault/input.csv");
    assert.equal(r.status, 200);
    assert.deepEqual(
      Buffer.from(await r.arrayBuffer()),
      Buffer.from(base64, "base64"),
    );
  }
  assert.equal((await fetch(base + "licenses/OBA-MIT.txt")).status, 200);
  assert.deepEqual(errors, []);
  await page.goto(base + "#about");
  const about = await page.getByRole("main").innerText();
  assert.match(about, /ACE IoT Solutions has spearheaded/);
  assert.match(about, /other organizations/);
  assert.ok(
    (
      await page
        .getByRole("link", {
          name: "Coordination and contribution",
          exact: true,
        })
        .getAttribute("href")
    ).endsWith("/docs/governance.md"),
  );
  const receipt = {
    baseUrl: base,
    verifiedAt: new Date().toISOString(),
    buildCommit: matrix.buildCommit,
    pages,
    vectorsPassed: outputs.length,
    interactiveBoundaryChanged: "pass -> fault",
    implementedMatrixCells: 96,
    cdlSourceCopiesVerified: cdlCopies,
    originalVectorDownloadsVerified: 16,
    licenseNoticeHttpStatus: 200,
    pageErrors: errors,
  };
  writeFileSync(
    join(output, "canonical-live.json"),
    JSON.stringify(receipt, null, 2) + "\n",
  );
  await page.screenshot({
    path: join(output, "canonical-fc01.png"),
    fullPage: false,
  });
  console.log(JSON.stringify(receipt, null, 2));
} finally {
  await browser.close();
}
