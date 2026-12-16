/** One instrumented ABBA diagnostic; never an acceptance/retry runner. */
import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import zlib from "node:zlib";
import { spawn } from "node:child_process";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";
import { installHooks, actions, reference } from "./browser.mjs";
import {
  A,
  B,
  productDiff,
  git,
  source,
  shipping,
  context,
  write,
  sha,
} from "./custody.mjs";
const [oldRoot, newRoot, out] = process.argv.slice(2);
assert.equal(
  process.env.OBA_RESET_LINUX_DIAGNOSTIC_GO,
  `${A}:${B}:ABBA80`,
  "Explicit diagnostic approval required",
);
assert.ok(oldRoot && newRoot && out);
assert.ok(!fs.existsSync(out), "Never overwrite or repeat a diagnostic output");
fs.mkdirSync(out, { recursive: true });
process.on("uncaughtException", (error) => {
  write(path.join(out, "first-setup-failure.json"), {
    message: String(error),
    stack: error.stack,
  });
  process.exitCode = 1;
});
const servers = [];
const roots = { A: oldRoot, B: newRoot };
const bases = { A: "http://127.0.0.1:4410", B: "http://127.0.0.1:4411" };
const sourceFreeze = { A: source(oldRoot, A), B: source(newRoot, B) };
assert.deepEqual(
  git(oldRoot, "diff", "--name-only", A, B).split("\n").sort(),
  productDiff,
);
assert.equal(sourceFreeze.A.lockSha256, sourceFreeze.B.lockSha256);
const fixtureModule = await import(
  pathToFileURL(path.join(oldRoot, "web/browser/reset-trim-fixtures.ts"))
);
const fixture = fixtureModule.resetTrimCohort("openfdd.reset-1", 2000);
write(path.join(out, "fixture.json"), fixture);
write(path.join(out, "source-freeze.json"), sourceFreeze);
const driverFiles = [
  "browser.mjs",
  "custody.mjs",
  "run.mjs",
  "prepare.sh",
  "../../../.github/workflows/reset-linux-diagnostic.yml",
];
write(
  path.join(out, "driver-freeze.json"),
  driverFiles.map((name) => ({
    name,
    sha256: sha(fs.readFileSync(new URL(name, import.meta.url))),
  })),
);
context(path.join(out, "context-before.txt"));
async function startPreview(arm) {
  const root = roots[arm],
    port = new URL(bases[arm]).port;
  const log = fs.openSync(path.join(out, `preview-${arm}.log`), "wx");
  const server = spawn(
    process.execPath,
    [
      path.join(root, "web/node_modules/vite/bin/vite.js"),
      "preview",
      "--host",
      "127.0.0.1",
      "--port",
      port,
      "--strictPort",
    ],
    { cwd: path.join(root, "web"), stdio: ["ignore", log, log] },
  );
  fs.closeSync(log);
  servers.push(server);
  for (let index = 0; index < 100; index++) {
    if (server.exitCode !== null)
      throw Error(`Preview ${arm} exited ${server.exitCode}`);
    try {
      if ((await fetch(bases[arm] + "/index.html")).ok) return;
    } catch {
      /* startup only */
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw Error(`Preview ${arm} startup timed out`);
}
async function stopTrace(cdp, folder) {
  const finished = new Promise((resolve) =>
    cdp.once("Tracing.tracingComplete", resolve),
  );
  await cdp.send("Tracing.end");
  const { stream } = await finished;
  const file = fs.openSync(path.join(folder, "trace.json"), "wx");
  try {
    for (;;) {
      const chunk = await cdp.send("IO.read", { handle: stream });
      fs.writeSync(
        file,
        Buffer.from(chunk.data, chunk.base64Encoded ? "base64" : "utf8"),
      );
      if (chunk.eof) break;
    }
  } finally {
    fs.closeSync(file);
    await cdp.send("IO.close", { handle: stream });
  }
}
const blocks = [];
let commonWorker, commonWasm, commonExports;
async function block(arm, index) {
  const folder = path.join(out, `${index}-${arm}`);
  fs.mkdirSync(folder);
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const errors = [],
    requests = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  page.on("request", (request) => requests.push(request.url()));
  await page.addInitScript(installHooks);
  let traced = false,
    profiled = false,
    cdp;
  try {
    const workerPromise = page.waitForEvent("worker", {
      predicate: (worker) =>
        /\/resetTrim\.worker[-.]/.test(new URL(worker.url()).pathname),
    });
    await page.goto(bases[arm] + "/#rules/openfdd.reset-1");
    const button = page.getByRole("button", {
      name: "Evaluate native RESET/TRIM",
      exact: true,
    });
    await button.waitFor();
    await page
      .getByLabel("Original raw JSON request", { exact: true })
      .fill(JSON.stringify(fixture.request));
    await button.click();
    const worker = await workerPromise;
    await page.locator('[data-view-index="0"]').waitFor();
    const beforeHttp = await shipping(bases[arm], roots[arm], worker.url());
    write(path.join(folder, "http-before.json"), beforeHttp);
    commonWorker ??= beforeHttp[2].sha256;
    commonWasm ??= beforeHttp[3].sha256;
    assert.equal(beforeHttp[2].sha256, commonWorker);
    assert.equal(beforeHttp[3].sha256, commonWasm);
    const expected = await page.evaluate(reference, {
      workerUrl: worker.url(),
      fixture,
    });
    commonExports ??= expected.map((x) => sha(x.exported));
    assert.deepEqual(
      expected.map((x) => sha(x.exported)),
      commonExports,
    );
    for (let state = 0; state < 2; state++) {
      fs.writeFileSync(
        path.join(folder, `native-reference-${state}.json.gz`),
        zlib.gzipSync(expected[state].exported),
      );
      fs.writeFileSync(
        path.join(folder, `request-${state}.json`),
        expected[state].requestJson,
      );
    }
    write(path.join(folder, "reference-custody.json"), {
      regressionOnly: true,
      exports: commonExports,
      requests: expected.map((x) => sha(x.requestJson)),
      timelineRows: 2000,
    });
    cdp = await page.context().newCDPSession(page);
    write(path.join(folder, "browser-protocol.json"), {
      version: await cdp.send("Browser.getVersion"),
      commandLine: await cdp.send("Browser.getBrowserCommandLine"),
      profilerSamplingIntervalMicroseconds: 1000,
      domains: await cdp.send("Schema.getDomains"),
      traceCategories: await cdp.send("Tracing.getCategories"),
      executable: chromium.executablePath(),
      executableSha256: sha(fs.readFileSync(chromium.executablePath())),
    });
    await cdp.send("Performance.enable");
    const metricsBefore = await cdp.send("Performance.getMetrics");
    await cdp.send("Profiler.enable");
    await cdp.send("Profiler.setSamplingInterval", { interval: 1000 });
    await cdp.send("Profiler.start");
    profiled = true;
    const traceConfig = {
      categories:
        "devtools.timeline,v8,blink.user_timing,disabled-by-default-devtools.timeline",
      transferMode: "ReturnAsStream",
    };
    write(path.join(folder, "trace-config.json"), traceConfig);
    await cdp.send("Tracing.start", traceConfig);
    traced = true;
    const data = await page.evaluate(
      actions,
      expected.map(({ timeline, summary }) => ({ timeline, summary })),
    );
    // Capture the final post-endpoint paint/style work without moving an action endpoint.
    await page.evaluate(
      () => new Promise((resolve) => requestAnimationFrame(resolve)),
    );
    await stopTrace(cdp, folder);
    traced = false;
    write(
      path.join(folder, "main.cpuprofile"),
      (await cdp.send("Profiler.stop")).profile,
    );
    profiled = false;
    const metricsAfter = await cdp.send("Performance.getMetrics");
    write(path.join(folder, "raw.json"), {
      ...data,
      metricsBefore,
      metricsAfter,
    });
    assert.equal(
      data.requests.length,
      20,
      "Exactly20 measured native evaluations",
    );
    for (let i = 0; i < 20; i++) {
      assert.equal(data.requests[i].action, i);
      assert.deepEqual(
        JSON.parse(data.requests[i].requestJson),
        JSON.parse(expected[i % 2].requestJson),
      );
      for (const phase of ["input", "postBegin", "postEnd", "reply", "dom"])
        assert.equal(
          data.stages.filter((x) => x.action === i && x.phase === phase).length,
          1,
          `Stage ${i}:${phase}`,
        );
    }
    const download = page.waitForEvent("download");
    await page
      .getByRole("button", {
        name: "Download exact native response JSON",
        exact: true,
      })
      .click();
    const file = await download;
    assert.equal(
      fs.readFileSync(await file.path(), "utf8"),
      expected[1].exported,
    );
    await file.saveAs(path.join(folder, "final-full2000.json"));
    const afterHttp = await shipping(bases[arm], roots[arm], worker.url());
    assert.deepEqual(afterHttp, beforeHttp);
    write(path.join(folder, "http-after.json"), afterHttp);
    assert.deepEqual(errors, []);
    assert.ok(
      requests.every(
        (url) =>
          /^(blob|data):/.test(url) || new URL(url).origin === bases[arm],
      ),
    );
    write(path.join(folder, "proof.json"), {
      all200x9Fields: true,
      summaries: true,
      full2000ExactExport: true,
      expectedRequestBodies: true,
      nativeEvaluations: 20,
      errors,
      network: requests,
      diagnosticOnly: true,
    });
    blocks.push({ arm, index, measured: data.measured, folder });
    write(path.join(out, "progress.json"), blocks);
  } catch (error) {
    await page
      .evaluate(() => window.__resetDiagnostic)
      .then((data) =>
        write(path.join(folder, "partial-browser-state.json"), data),
      )
      .catch(() => {});
    write(path.join(folder, "first-failure.json"), {
      message: String(error),
      stack: error.stack,
      errors,
      requests,
    });
    throw error;
  } finally {
    if (traced)
      await stopTrace(cdp, folder).catch((error) =>
        fs.writeFileSync(
          path.join(folder, "trace-stop-error.txt"),
          String(error),
        ),
      );
    if (profiled)
      await cdp
        .send("Profiler.stop")
        .then((x) => write(path.join(folder, "main.cpuprofile"), x.profile))
        .catch(() => {});
    await browser.close();
  }
}
try {
  await startPreview("A");
  await startPreview("B");
  for (const [index, arm] of ["A", "B", "B", "A"].entries())
    await block(arm, index);
  const stats = {};
  for (const arm of ["A", "B"]) {
    const samples = blocks
      .filter((x) => x.arm === arm)
      .flatMap((x) => x.measured);
    const sorted = [...samples].sort((a, b) => a - b);
    assert.equal(samples.length, 40);
    stats[arm] = {
      samples,
      mean: samples.reduce((a, b) => a + b, 0) / 40,
      medianUpper: sorted[20],
      p95: sorted[Math.ceil(0.95 * 40) - 1],
      max: sorted.at(-1),
      cold: blocks.filter((x) => x.arm === arm).map((x) => x.measured[0]),
    };
  }
  assert.deepEqual(
    { A: source(oldRoot, A), B: source(newRoot, B) },
    sourceFreeze,
  );
  write(path.join(out, "result.json"), {
    diagnosticOnly: true,
    acceptanceClaim: false,
    actions: 80,
    blocks,
    stats,
    sourceFreeze,
    commonWorker,
    commonWasm,
    commonExports,
  });
} catch (error) {
  write(path.join(out, "first-failure.json"), {
    message: String(error),
    stack: error.stack,
  });
  process.exitCode = 1;
} finally {
  context(path.join(out, "context-after.txt"));
  for (const server of servers) server.kill("SIGTERM");
}
