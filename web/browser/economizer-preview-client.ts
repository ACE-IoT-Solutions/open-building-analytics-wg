/** Test-only transport adaptation. Nothing here is imported into the product build. */
import assert from "node:assert/strict";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import ts from "typescript";
import { test, type Page } from "@playwright/test";
import type { EconomizerEngine } from "../src/lib/economizer/runtime";

const cards = Array.from({ length: 6 }, (_, index) =>
  JSON.parse(
    readFileSync(
      new URL(
        `../../rules/openfdd/econ-${index + 1}/card.yaml`,
        import.meta.url,
      ),
      "utf8",
    ),
  ),
);
/** Explicit 0/negative mode still qualifies genuinely unavailable artifacts. */
export const positive =
  process.env.ECONOMIZER_NEGATIVE !== "1" &&
  (process.env.ECONOMIZER_POSITIVE === undefined
    ? cards.every(
        (card) =>
          ["implemented", "verified"].includes(
            card.implementations.rust.status,
          ) && card.implementations.rust.path,
      )
    : process.env.ECONOMIZER_POSITIVE === "1");

const runtimePath = new URL(
  "../src/lib/economizer/runtime.ts",
  import.meta.url,
);
const original = readFileSync(runtimePath, "utf8");
const expression =
  /new URL\(\s*["']\.\.\/\.\.\/workers\/economizer\.worker\.ts["']\s*,\s*import\.meta\.url\s*,?\s*\)/g;
assert.equal(
  [...original.matchAll(expression)].length,
  1,
  "Expected exactly one production worker URL expression.",
);
// No method or arithmetic rewrite: the sole expression change supplies the observed built URL.
const transport = ts.transpileModule(
  original.replace(expression, "observedWorkerUrl"),
  {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2022,
    },
  },
).outputText;
const observed = new WeakMap<Page, Promise<string>>();
export function observeEconomizerWorker(page: Page) {
  let resolve: (url: string) => void = () => {};
  const ready = new Promise<string>((accept) => {
    resolve = accept;
  });
  observed.set(page, ready);
  page.on("worker", (worker) => {
    if (
      /(?:^|\/)economizer\.worker(?:[-.]|$)/.test(
        new URL(worker.url()).pathname,
      )
    )
      resolve(worker.url());
  });
}
/** Execute the unchanged production protocol client against the actual workspace worker asset. */
export async function nativeTransport<T, A>(
  page: Page,
  callback: (Engine: typeof EconomizerEngine, argument: A) => Promise<T>,
  argument: A,
): Promise<T> {
  const awaiting = observed.get(page);
  assert.ok(awaiting, "Observe the real workspace worker before navigation.");
  let timeout: ReturnType<typeof setTimeout> | undefined;
  const url = await Promise.race([
    awaiting,
    new Promise<never>((_, reject) => {
      timeout = setTimeout(
        () =>
          reject(
            new Error("Actual economizer workspace worker was not observed."),
          ),
        30000,
      );
    }),
  ]).finally(() => clearTimeout(timeout));
  await test.info().attach("actual-economizer-worker-url", {
    body: url,
    contentType: "text/plain",
  });
  return page.evaluate(
    async ({ transport, url, callback, argument }) => {
      const Engine = new Function(
        "exports",
        "observedWorkerUrl",
        `${transport};return exports.EconomizerEngine;`,
      )({}, url);
      return new Function(
        "EconomizerEngine",
        "argument",
        `return (${callback})(EconomizerEngine, argument);`,
      )(Engine, argument);
    },
    { transport, url, callback: callback.toString(), argument },
  );
}

/** Own each capture through Playwright so a different project's cleanup cannot erase it. */
export async function retainEvidence(name: string, value: unknown) {
  const info = test.info();
  const path = info.outputPath(`${name}.json`);
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, JSON.stringify(value, null, 2));
  await info.attach(name, { path, contentType: "application/json" });
}
