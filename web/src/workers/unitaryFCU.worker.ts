/// <reference lib="webworker" />
import init, {
  preflight_unitary_fcu,
  run_unitary_fcu,
} from "../../pkg/oba_wasm";
import type {
  Command,
  Page,
  Reply,
  Section,
  Snapshot,
} from "../lib/unitary-fcu/protocol";
const ready = init(),
  session = crypto.randomUUID();
let sequence = 0;
interface Output {
  transportId: string;
  policyId: string;
  ruleId: string;
  equipmentId: string;
  result: {
    policyId: string;
    summary: Record<string, unknown>;
    raw: unknown[];
    unsuppressedConfirmed: unknown[];
    confirmed: unknown[];
  };
  trace: {
    timestampUtc: unknown[];
    state: unknown[];
    processedMeans: Record<string, unknown[]>;
    transitionCount: unknown[];
    rawReason: unknown[];
    operatorSuppression: unknown[];
    heldSeconds: unknown[];
    segments: Record<string, unknown>[];
  };
}
let stored:
  | { token: string; requestJson: string; resultJson: string; output: Output }
  | undefined;
function fail(code: string, path: string, message: string): never {
  throw { code, path, message };
}
function checked(raw: string) {
  const value = JSON.parse(raw);
  if (value.error) throw { ...value.error, nativeJson: raw };
  return value;
}
function originalText(value: unknown): void {
  if (typeof value !== "string") return; // Let native transport reject other kinds.
  for (let i = 0; i < value.length; i++) {
    const code = value.charCodeAt(i);
    if (code >= 0xd800 && code <= 0xdbff) {
      const next = value.charCodeAt(++i);
      if (next >= 0xdc00 && next <= 0xdfff) continue;
    } else if (code < 0xdc00 || code > 0xdfff) continue;
    fail(
      "worker_transport",
      "/requestJson",
      "Literal JSON text must contain well-formed Unicode; escaped JSON units are validated by Rust.",
    );
  }
}
const traceFields = [
  "timestampUtc",
  "state",
  "transitionCount",
  "rawReason",
  "operatorSuppression",
  "heldSeconds",
] as const;
const resultFields = ["raw", "unsuppressedConfirmed", "confirmed"] as const;
function page(section: Section, start: number): Page {
  if (section !== "rows" && section !== "segments")
    fail("worker_transport", "/section", "Unknown native section.");
  if (!stored) fail("stale_snapshot", "/token", "Snapshot has been released.");
  if (!Number.isSafeInteger(start) || start < 0)
    fail("worker_transport", "/start", "Index must be a nonnegative integer.");
  const { output } = stored;
  if (section === "segments")
    return { start, rows: output.trace.segments.slice(start, start + 200) };
  const end = Math.min(start + 200, output.trace.timestampUtc.length);
  return {
    start,
    rows: Array.from({ length: Math.max(0, end - start) }, (_, offset) => {
      const index = start + offset;
      return Object.fromEntries([
        ...traceFields.map((key) => [key, output.trace[key][index]]),
        ...resultFields.map((key) => [key, output.result[key][index]]),
        ...Object.entries(output.trace.processedMeans).map(([key, values]) => [
          "processedMeans." + key,
          values[index],
        ]),
      ]);
    }),
  };
}
self.onmessage = async ({ data }: MessageEvent<Command & { id: number }>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "clear") {
      stored = undefined;
      result = null;
    } else if (data.type === "boot") {
      stored = undefined;
      checked(preflight_unitary_fcu(data.ruleId));
      result = { ready: true };
    } else if (data.type === "evaluate") {
      stored = undefined;
      checked(preflight_unitary_fcu(data.ruleId)); // Before requestJson access.
      originalText(data.requestJson); // Reject lossy JS-to-UTF8 conversion before the bridge.
      const resultJson = run_unitary_fcu(data.ruleId, data.requestJson);
      const output: Output = checked(resultJson);
      if (typeof data.requestJson !== "string")
        fail(
          "worker_transport",
          "/requestJson",
          "Native success requires literal JSON text.",
        );
      const token = `${session}:${++sequence}`;
      stored = { token, requestJson: data.requestJson, resultJson, output };
      result = {
        token,
        metadata: {
          transportId: output.transportId,
          policyId: output.policyId,
          ruleId: output.ruleId,
          equipmentId: output.equipmentId,
          "result.policyId": output.result.policyId,
        },
        summary: output.result.summary,
        rowCount: output.trace.timestampUtc.length,
        segmentCount: output.trace.segments.length,
        rowFields: [
          ...traceFields,
          ...resultFields,
          ...Object.keys(output.trace.processedMeans).map(
            (key) => "processedMeans." + key,
          ),
        ],
        segmentFields: Object.keys(output.trace.segments[0] ?? {}),
        rows: page("rows", 0),
        segments: page("segments", 0),
      } satisfies Snapshot;
    } else {
      if (!stored || stored.token !== data.token)
        fail("stale_snapshot", "/token", "Snapshot has been released.");
      result =
        data.type === "export"
          ? { requestJson: stored.requestJson, resultJson: stored.resultJson }
          : page(data.section, data.start);
    }
    self.postMessage({ id: data.id, result });
  } catch (failure) {
    stored = undefined;
    const error: NonNullable<Reply["error"]> =
      failure && typeof failure === "object" && "code" in failure
        ? (failure as NonNullable<Reply["error"]>)
        : {
            code: "worker_transport",
            path: "/worker",
            message: String(failure),
          };
    self.postMessage({ id: data.id, error });
  }
};
