/// <reference lib="webworker" />
import init, { run_vpacc, VpaccBatch } from "../../pkg/oba_wasm";
import { csvFrame, fragment, requestJson } from "../lib/vpacc/transport";
import type {
  Output,
  Reply,
  Request,
  Row,
  Snapshot,
  View,
} from "../lib/vpacc/protocol";
const ready = init(),
  session = crypto.randomUUID();
let sequence = 0;
let source:
  | {
      ruleId: string;
      binding: string;
      frame?: string;
      timestamps?: unknown[];
      batch?: VpaccBatch;
    }
  | undefined;
let stored:
  | {
      token: string;
      raw: string;
      request: string;
      output: Output;
      timestamps?: unknown[];
      limits: Snapshot["limits"];
    }
  | undefined;
const scalarNames = [
  "upperPeak",
  "lowerPeak",
  "upperCrossingCount",
  "lowerCrossingCount",
  "validSampleCount",
  "unknownOccupancySeconds",
] as const;
function fail(code: string, path: string): never {
  throw { code, path };
}
function error(value: unknown): NonNullable<Reply["error"]> {
  return value &&
    typeof value === "object" &&
    "code" in value &&
    "path" in value &&
    typeof value.code === "string" &&
    typeof value.path === "string"
    ? {
        code: value.code,
        path: value.path,
        ...("nativeJson" in value && typeof value.nativeJson === "string"
          ? { nativeJson: value.nativeJson }
          : {}),
      }
    : { code: "invalid_configuration", path: "" };
}
function releaseBatch() {
  source?.batch?.free();
  if (source) source.batch = undefined;
}
function native(
  ruleId: string,
  request: string,
): { raw: string; value: Output | { error: { code: string; path: string } } } {
  const raw = run_vpacc(ruleId, request);
  return { raw, value: JSON.parse(raw) };
}
function guard(ruleId: string) {
  const checked = native(ruleId, "{}"),
    value = checked.value;
  if (
    "error" in value &&
    !(
      value.error.code === "invalid_configuration" &&
      value.error.path === "/vpaccBinding"
    )
  )
    throw { ...value.error, nativeJson: checked.raw };
}
function point(index: number): Row {
  if (!stored) fail("invalid_configuration", "/snapshotToken");
  if (!stored.timestamps) {
    stored.timestamps = JSON.parse(stored.request).frame.timestamps;
    if (source) source.timestamps = stored.timestamps;
  }
  const { output, timestamps } = stored,
    d = output.diagnostics;
  return {
    index,
    timestamp: timestamps![index],
    raw: output.raw[index],
    confirmed: output.confirmed[index],
    error: d.error[index],
    normalizedScore: d.normalizedScore[index],
    upperCusum: d.upperCusum[index],
    lowerCusum: d.lowerCusum[index],
    rowReason: d.rowReason[index],
    resetReasons: d.resetReasons[index],
    occupiedState: d.occupiedState[index],
    occupiedElapsedMicroseconds: d.occupiedElapsedMicroseconds[index],
    upperCrossing: d.upperCrossing[index],
    lowerCrossing: d.lowerCrossing[index],
  };
}
function window(start: number, count = 200): View {
  if (
    !stored ||
    !Number.isSafeInteger(start) ||
    start < 0 ||
    !Number.isSafeInteger(count) ||
    count < 1 ||
    count > 200
  )
    fail("invalid_configuration", "/window");
  return {
    start,
    rows: Array.from(
      {
        length: Math.min(count, Math.max(0, stored.output.raw.length - start)),
      },
      (_, offset) => point(start + offset),
    ),
  };
}
function retain(
  raw: string,
  request: string,
  index?: number,
  parsedOutput?: Output | { error: { code: string; path: string } },
): Snapshot {
  const output =
    parsedOutput ||
    (JSON.parse(raw) as Output | { error: { code: string; path: string } });
  if ("error" in output) throw { ...output.error, nativeJson: raw };
  const keys = ["policyId", "raw", "confirmed", "summary", "diagnostics"];
  if (
    Object.keys(output).length !== 5 ||
    keys.some((key) => !(key in output)) ||
    output.diagnostics.diagnosticsVersion !== "oba-vpacc-diagnostics-v1"
  )
    fail("invalid_configuration", "/output");
  const count = output.raw.length;
  const calibration =
    count && source
      ? JSON.parse(source.binding).calibration
      : count && Number.isSafeInteger(index)
        ? JSON.parse(request).vpaccBinding.calibration
        : null;
  const limits = calibration
    ? { upper: calibration.hPlus, lower: -calibration.hMinus }
    : null;
  const token = `${session}:${++sequence}`;
  stored = {
    token,
    raw,
    request,
    output,
    timestamps: source?.timestamps,
    limits,
  };
  return {
    token,
    count,
    policyId: output.policyId,
    summary: output.summary,
    statistics: Object.fromEntries(
      scalarNames.map((key) => [key, output.diagnostics[key]]),
    ),
    limits,
    ...(Number.isSafeInteger(index) && index! >= 0 && index! < count
      ? { view: window(Math.max(0, Math.min(index! - 99, count - 200))) }
      : {}),
  };
}
self.onmessage = async ({ data }: MessageEvent<Request>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "boot") {
      guard(data.ruleId);
      result = { ready: true };
    } else if (
      data.type === "evaluate" ||
      data.type === "fragments" ||
      data.type === "csv" ||
      data.type === "parameters"
    ) {
      stored = undefined;
      if (data.type !== "parameters") {
        releaseBatch();
        source = undefined;
      }
      guard(data.ruleId);
      let request: string;
      let parameterText: string | undefined;
      if (data.type === "evaluate") request = data.requestJson;
      else if (data.type === "fragments") {
        request = requestJson(
          data.bindingJson,
          data.paramsJson,
          data.frameJson,
        );
        source = {
          ruleId: data.ruleId,
          binding: data.bindingJson,
          frame: data.frameJson,
        };
      } else if (data.type === "csv") {
        const config = requestJson(data.bindingJson, data.paramsJson),
          check = native(data.ruleId, config);
        if (!("error" in check.value)) {
          source = { ruleId: data.ruleId, binding: data.bindingJson };
          result = retain(check.raw, config, data.viewIndex, check.value);
          self.postMessage({ id: data.id, result });
          return;
        }
        if (!(
          check.value.error.code === "invalid_configuration" &&
          check.value.error.path === "/frame"
        ))
          throw { ...check.value.error, nativeJson: check.raw };
        let frame: string;
        try {
          frame = csvFrame(data.bytes, data.bindingJson);
        } catch {
          fail("missing_column", "/frame/columns");
        }
        request = requestJson(data.bindingJson, data.paramsJson, frame);
        source = { ruleId: data.ruleId, binding: data.bindingJson, frame };
      } else {
        if (!source || source.ruleId !== data.ruleId)
          fail("invalid_configuration", "/frame");
        // Preserve the original fragment validation and template coercion exactly once.
        parameterText = `${fragment(data.paramsJson)}`;
        // Binding/frame fragments were validated when this private source was captured.
        request = `{"params":${parameterText},"vpaccBinding":${source.binding}${source.frame === undefined ? "" : `,"frame":${source.frame}`}}`;
      }
      let evaluated;
      if (source) {
        if (!source.batch) source.batch = new VpaccBatch(data.ruleId, request);
        const raw =
          data.type === "parameters"
            ? source.batch.run(data.ruleId, parameterText!)
            : source.batch.evaluate(data.ruleId);
        evaluated = { raw, value: JSON.parse(raw) };
      } else evaluated = native(data.ruleId, request);
      result = retain(evaluated.raw, request, data.viewIndex, evaluated.value);
    } else if (data.type === "clear" || data.type === "invalidate") {
      stored = undefined;
      if (data.type === "clear") {
        releaseBatch();
        source = undefined;
      }
      result = null;
    } else {
      if (!stored || stored.token !== data.token)
        fail("invalid_configuration", "/snapshotToken");
      if (data.type === "export")
        result = { resultJson: stored.raw, requestJson: stored.request };
      else result = window(data.start, data.count);
    }
    self.postMessage({ id: data.id, result });
  } catch (value) {
    releaseBatch();
    if (typeof value === "string") {
      try {
        const parsed = JSON.parse(value);
        if (parsed.error) value = { ...parsed.error, nativeJson: value };
      } catch {
        /* Ordinary errors retain the existing configuration refusal. */
      }
    }
    self.postMessage({ id: data.id, error: error(value) });
  }
};
