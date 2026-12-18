/** Test-only production protocol client; real observed worker assets, no app hooks. */
import assert from "node:assert/strict";
import { freshSZVAVWorkerAssetUrl } from "./unitary-szvav-worker-url";
import { readFileSync } from "node:fs";
import ts from "typescript";
import type { Page } from "@playwright/test";
import type { UnitarySZVAVEngine } from "../src/lib/unitary-szvav/runtime";
const source = readFileSync(
  new URL("../src/lib/unitary-szvav/runtime.ts", import.meta.url),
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
export function observeUnitarySZVAVWorker(page: Page) {
  let resolve: (url: string) => void = () => {};
  observed.set(
    page,
    new Promise<string>((accept) => {
      resolve = accept;
    }),
  );
  page.on("worker", (worker) => {
    if (
      /(?:^|\/)unitarySZVAV\.worker(?:[-.]|$)/.test(
        new URL(worker.url()).pathname,
      )
    )
      resolve(freshSZVAVWorkerAssetUrl(worker.url()));
  });
}
export async function unitarySZVAVTransport<T, A>(
  page: Page,
  callback: (Engine: typeof UnitarySZVAVEngine, argument: A) => Promise<T>,
  argument: A,
): Promise<T> {
  const awaited = observed.get(page);
  assert.ok(awaited);
  let timer: ReturnType<typeof setTimeout> | undefined;
  const url = await Promise.race([
    awaited,
    new Promise<never>((_, reject) => {
      timer = setTimeout(
        () => reject(new Error("No actual SZVAV workspace worker")),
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
      return new Function(
        "UnitarySZVAVEngine",
        "argument",
        `return (${callback})(UnitarySZVAVEngine,argument);`,
      )(Engine, argument);
    },
    { transport, url, callback: callback.toString(), argument },
  );
}

/** Expose only an already observed shipping asset URL to the raw protocol test. */
export async function observedSZVAVWorkerUrl(page: Page): Promise<string> {
  const url = observed.get(page);
  assert.ok(url);
  return url;
}
