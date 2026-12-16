/** Test-only production protocol client; real observed worker assets, no app hooks. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import ts from "typescript";
import type { Page } from "@playwright/test";
import type { ResetTrimEngine } from "../src/lib/resetTrim/runtime";
const source = readFileSync(
  new URL("../src/lib/resetTrim/runtime.ts", import.meta.url),
  "utf8",
);
const uri =
  /new URL\(\s*["']\.\.\/\.\.\/workers\/resetTrim\.worker\.ts["']\s*,\s*import\.meta\.url\s*,?\s*\)/g;
assert.equal([...source.matchAll(uri)].length, 1);
const transport = ts.transpileModule(source.replace(uri, "observedWorkerUrl"), {
  compilerOptions: {
    module: ts.ModuleKind.CommonJS,
    target: ts.ScriptTarget.ES2022,
  },
}).outputText;
const observed = new WeakMap<Page, Promise<string>>();
export function observeResetTrimWorker(page: Page) {
  let resolve: (url: string) => void = () => {};
  observed.set(
    page,
    new Promise<string>((accept) => {
      resolve = accept;
    }),
  );
  page.on("worker", (worker) => {
    if (
      /(?:^|\/)resetTrim\.worker(?:[-.]|$)/.test(new URL(worker.url()).pathname)
    )
      resolve(worker.url());
  });
}
export async function resetTrimTransport<T, A>(
  page: Page,
  callback: (Engine: typeof ResetTrimEngine, argument: A) => Promise<T>,
  argument: A,
): Promise<T> {
  const awaited = observed.get(page);
  assert.ok(awaited);
  let timer: ReturnType<typeof setTimeout> | undefined;
  const url = await Promise.race([
    awaited,
    new Promise<never>((_, reject) => {
      timer = setTimeout(
        () => reject(new Error("No actual RESET/TRIM workspace worker")),
        30000,
      );
    }),
  ]).finally(() => clearTimeout(timer));
  return page.evaluate(
    async ({ transport, url, callback, argument }) => {
      const Engine = new Function(
        "exports",
        "observedWorkerUrl",
        `${transport};return exports.ResetTrimEngine;`,
      )({}, url);
      return new Function(
        "ResetTrimEngine",
        "argument",
        `return (${callback})(ResetTrimEngine,argument);`,
      )(Engine, argument);
    },
    { transport, url, callback: callback.toString(), argument },
  );
}
