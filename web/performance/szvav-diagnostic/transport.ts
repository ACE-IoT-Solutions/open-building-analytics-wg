/** Original protocol and measureWorker bytes; only outside-clock termination is deferred. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import ts from "typescript";
import type { Page } from "@playwright/test";
import type { UnitarySZVAVEngine } from "../../src/lib/unitary-szvav/runtime";
import { freshSZVAVWorkerAssetUrl } from "../../browser/unitary-szvav-worker-url";
const source = readFileSync(
  new URL("../../src/lib/unitary-szvav/runtime.ts", import.meta.url),
  "utf8",
);
const uri =
  /new URL\(\s*["']\.\.\/\.\.\/workers\/unitarySZVAV\.worker\.ts["']\s*,\s*import\.meta\.url\s*,?\s*\)/g;
assert.equal([...source.matchAll(uri)].length, 1);
const transport = ts.transpileModule(source.replace(uri, "observedWorkerUrl"), {
  compilerOptions: {
    module: ts.ModuleKind.CommonJS,
    target: ts.ScriptTarget.ES2022,
  },
}).outputText;
const observed = new WeakMap<Page, Promise<string>>();
export function observeDiagnosticWorker(page: Page) {
  observed.set(
    page,
    new Promise((resolve) =>
      page.on("worker", (worker) => {
        const url = new URL(worker.url());
        if (/unitarySZVAV\.worker/.test(url.pathname)) {
          // Preserve the actual asset URL, but never reuse the UI worker's UUID.
          resolve(freshSZVAVWorkerAssetUrl(worker.url()));
        }
      }),
    ),
  );
}
export async function diagnosticTransport<T, A>(
  page: Page,
  callback: (Engine: typeof UnitarySZVAVEngine, argument: A) => Promise<T>,
  argument: A,
): Promise<T> {
  const pending = observed.get(page);
  assert.ok(pending);
  let timer: ReturnType<typeof setTimeout> | undefined;
  const url = await Promise.race([
    pending,
    new Promise<never>((_, reject) => {
      timer = setTimeout(
        () => reject(Error("No actual diagnostic worker asset")),
        30000,
      );
    }),
  ]).finally(() => clearTimeout(timer));
  return page.evaluate(
    async ({ transport, url, callback, argument }) => {
      const Engine = new Function(
        "exports",
        "observedWorkerUrl",
        "require",
        `${transport};return exports.UnitarySZVAVEngine;`,
      )({}, url, () => ({ PROFILE_ID: "oba-unitary-szvav-json-v1" }));
      const deferred: (() => void)[] = [];
      Object.defineProperty(window, "__obaSzvavDeferredTermination", {
        value: deferred,
        configurable: true,
      });
      class InspectableEngine extends Engine {
        close() {
          // measureWorker already awaited logical clear after all timers/full export.
          // Retain only the engine/worker lifetime until external metadata inspection.
          if (deferred.length)
            throw Error("Unexpected extra protocol worker close");
          deferred.push(() => super.close());
        }
      }
      return new Function(
        "UnitarySZVAVEngine",
        "argument",
        `return (${callback})(UnitarySZVAVEngine,argument);`,
      )(InspectableEngine, argument);
    },
    { transport, url, callback: callback.toString(), argument },
  );
}
export async function terminateAfterCapture(page: Page) {
  await page.evaluate(() => {
    const own = window as unknown as {
      __obaSzvavDeferredTermination?: (() => void)[];
    };
    for (const close of own.__obaSzvavDeferredTermination ?? []) close();
    delete own.__obaSzvavDeferredTermination;
  });
}
