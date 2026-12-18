/** Exact source-bound diagnostic transform; normal worker and native ABI stay unchanged. */
import { createHash } from "node:crypto";
export const WORKER_SHA =
  "6d907061443625f9e1df423e26f04ecb100ccd01c203840fb650ac5ea69bc77b";
export const edits: [string, string, number][] = [
  ["const ready = init(),", "const ready = __observer.load(() => init()),", 1],
  [
    "function checked(raw: string)",
    "function checked(raw: string, __rpc: __Rpc)",
    1,
  ],
  [
    "const value = JSON.parse(raw);",
    'const value = __rpc.span("json-parse", () => JSON.parse(raw));',
    1,
  ],
  [
    "function failure(error: unknown)",
    "function failure(error: unknown, __rpc: __Rpc)",
    1,
  ],
  [
    "const value = JSON.parse(error);",
    'const value = __rpc.span("failure-json-parse", () => JSON.parse(error));',
    1,
  ],
  [
    "  let local: UnitarySzvavResult | undefined;",
    "  const __rpc = __observer.rpc(data?.id, data?.type);\n  let local: UnitarySzvavResult | undefined;",
    1,
  ],
  [
    "    await ready;",
    '    __rpc.begin("ready-await");\n    try { await ready; } finally { __rpc.end("ready-await"); }\n    __observer.readyObserved();',
    1,
  ],
  ["      release();", '      __rpc.span("release", release);', 3],
  ["    release();", '    __rpc.span("release", release);', 1],
  [
    "checked(preflight_unitary_szvav(data.ruleId));",
    'checked(__rpc.span("preflight", () => preflight_unitary_szvav(data.ruleId)), __rpc);',
    2,
  ],
  [
    "local = evaluate_unitary_szvav_owned(data.ruleId, data.requestJson);",
    'local = __rpc.span("evaluate-owned", () => evaluate_unitary_szvav_owned(data.ruleId, data.requestJson));',
    1,
  ],
  [
    "const bounded = checked(local.snapshot_json());",
    'const bounded = checked(__rpc.span("snapshot-json", () => local!.snapshot_json()), __rpc);',
    1,
  ],
  [
    "resultJson: stored.owner.export_json(),",
    'resultJson: __rpc.span("export-json", () => stored!.owner.export_json()),',
    1,
  ],
  [
    "checked(stored.owner.window_json(data.section, data.start));",
    'checked(__rpc.span("window-json", () => stored!.owner.window_json(data.section, data.start)), __rpc);',
    1,
  ],
  ["error: failure(error)", "error: failure(error, __rpc)", 1],
  [
    "    local?.free();",
    '    __rpc.span("cleanup-local", () => local?.free());',
    1,
  ],
];
export function transformWorker(
  source: string,
  preludePath: string,
  eventsPath: string,
) {
  if (createHash("sha256").update(source).digest("hex") !== WORKER_SHA)
    throw Error("Unreviewed production worker source; no diagnostic transform");
  let result = source;
  for (const [before, after, count] of edits) {
    if (result.split(before).length - 1 !== count)
      throw Error("Diagnostic insertion count differs: " + before);
    result = result.replaceAll(before, after);
  }
  return (
    `import { observer as __observer } from ${JSON.stringify(preludePath)};\n` +
    `import type { Rpc as __Rpc } from ${JSON.stringify(eventsPath)};\n` +
    result
  );
}
export function originalWorker(transformed: string) {
  let result = transformed.split("\n").slice(2).join("\n");
  for (const [before, after] of [...edits].reverse())
    result = result.replaceAll(after, before);
  if (createHash("sha256").update(result).digest("hex") !== WORKER_SHA)
    throw Error("Diagnostic transform did not preserve exact original source");
  return result;
}
