/// <reference lib="webworker" />
import init, {
  EconomizerBatch,
  preflight_economizer,
  run_economizer,
} from "../../pkg/oba_wasm";
import type {
  Output,
  Request,
  Snapshot,
  Reply,
  Observation,
} from "../lib/economizer/protocol";
import { configJson, csvFrame, requestJson } from "../lib/economizer/transport";
const ready = init();
const session = crypto.randomUUID();
let sequence = 0;
interface Frame {
  timestamps: unknown[];
  columns: Record<string, unknown[]>;
  equipment_ids?: string[];
}
let source:
  | {
      ruleId: string;
      frame: string;
      binding: string;
      weather?: string;
      batch?: EconomizerBatch;
      display?: Frame;
    }
  | undefined;
let stored:
  | {
      token: string;
      raw: string;
      request: string;
      output: Output;
      frame: Frame;
    }
  | undefined;
function point(index: number): Observation {
  if (!stored) fail("stale_snapshot", "/snapshotToken");
  const { frame, output } = stored;
  return {
    index,
    timestamp: frame.timestamps[index],
    values: Object.fromEntries(
      Object.entries(frame.columns).map(([key, values]) => [
        key,
        values[index],
      ]),
    ),
    ...(frame.equipment_ids ? { equipmentId: frame.equipment_ids[index] } : {}),
    raw: output.raw[index],
    confirmed: output.confirmed[index],
  };
}
/** Bounded display transport after a complete fresh native evaluation. */
function evaluationView(index: number | undefined): Pick<Snapshot, "view"> {
  if (
    !stored ||
    !Number.isSafeInteger(index) ||
    index! < 0 ||
    index! >= stored.output.raw.length
  )
    return {};
  const start = Math.max(
    0,
    Math.min(index! - 99, stored.output.raw.length - 200),
  );
  return {
    view: {
      start,
      rows: Array.from(
        { length: Math.min(200, stored.output.raw.length) },
        (_, offset) => point(start + offset),
      ),
    },
  };
}
function fail(code: string, path: string, message?: string): never {
  throw { code, path, message };
}
function nativeError(value: unknown): NonNullable<Reply["error"]> {
  let parsed = value;
  if (typeof value === "string") {
    try {
      parsed = JSON.parse(value);
    } catch {
      /* transport failure below */
    }
  }
  if (parsed && typeof parsed === "object" && "error" in parsed)
    parsed = parsed.error;
  if (
    parsed &&
    typeof parsed === "object" &&
    "code" in parsed &&
    "path" in parsed &&
    typeof parsed.code === "string" &&
    typeof parsed.path === "string"
  )
    return parsed as NonNullable<Reply["error"]>;
  return {
    code: "worker_transport_error",
    path: "/worker",
    message: value instanceof Error ? value.message : String(value),
  };
}
self.onmessage = async ({ data }: MessageEvent<Request>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "boot") {
      // Native availability/ID guard precedes inspection of configuration or CSV.
      try {
        preflight_economizer(data.ruleId, "{}");
      } catch (error) {
        if (nativeError(error).code !== "invalid_binding") throw error;
      }
      result = { ready: true };
    } else if (
      data.type === "evaluate" ||
      data.type === "csv" ||
      data.type === "parameters"
    ) {
      stored = undefined;
      if (data.type !== "parameters") {
        source?.batch?.free();
        source = undefined;
      }
      // '{}' deliberately fails binding only after the native ID/capability guard.
      try {
        preflight_economizer(data.ruleId, "{}");
      } catch (error) {
        if (nativeError(error).code !== "invalid_binding") throw error;
      }
      let request: string;
      if (data.type === "csv") {
        preflight_economizer(
          data.ruleId,
          configJson(
            data.bindingJson,
            data.paramsJson,
            data.weatherBytes !== undefined,
          ),
        );
        let frame: string, weather: string | undefined;
        try {
          frame = csvFrame(data.bytes, data.clock, data.identity);
        } catch (error) {
          fail("invalid_input", "/input/csv", String(error));
        }
        if (data.weatherBytes !== undefined) {
          try {
            weather = csvFrame(data.weatherBytes, data.weatherClock, "", true);
          } catch (error) {
            fail("invalid_input", "/weather/csv", String(error));
          }
        }
        source = {
          ruleId: data.ruleId,
          frame,
          binding: data.bindingJson,
          weather,
        };
        request = requestJson(
          frame,
          data.bindingJson,
          data.paramsJson,
          weather,
        );
      } else if (data.type === "parameters") {
        if (!source || source.ruleId !== data.ruleId)
          fail(
            "invalid_input",
            "/input",
            "Load a qualified source before parameter reevaluation.",
          );
        preflight_economizer(
          data.ruleId,
          configJson(
            source.binding,
            data.paramsJson,
            source.weather !== undefined,
          ),
        );
        // Immutable fragments were independently framed at CSV admission;
        // configJson above freshly frames parameters before native preflight.
        request = `{"frame":${source.frame},"params":${data.paramsJson},"economizerBinding":${source.binding}${source.weather === undefined ? "" : `,"weather":${source.weather}`}}`;
      } else {
        source = undefined;
        request = data.requestJson;
      }
      let raw: string;
      if (data.type === "evaluate") raw = run_economizer(data.ruleId, request);
      else {
        source!.batch ||= new EconomizerBatch(data.ruleId, request);
        raw = source!.batch.run(data.ruleId, data.paramsJson);
      }
      const output: Output = JSON.parse(raw);
      const keys = [
        "profileId",
        "raw",
        "confirmed",
        "summary",
        "sourceSummary",
      ];
      if (
        Object.keys(output).length !== 5 ||
        keys.some((key) => !(key in output)) ||
        !Array.isArray(output.raw) ||
        !Array.isArray(output.confirmed) ||
        output.raw.length !== output.confirmed.length ||
        output.raw.some((value) => typeof value !== "boolean") ||
        output.confirmed.some((value) => typeof value !== "boolean")
      )
        fail("internal_output_error", "/output");
      const token = `${session}:${++sequence}`;
      // The admitted display frame is immutable across parameter evaluations.
      const frame: Frame = source
        ? (source.display ||= JSON.parse(source.frame) as Frame)
        : (JSON.parse(request) as { frame: Frame }).frame;
      stored = { token, raw, request, output, frame };
      result = {
        token,
        ...(data.type !== "evaluate" ? evaluationView(data.viewIndex) : {}),
        count: output.raw.length,
        inputColumns: Object.keys(frame.columns),
        profileId: output.profileId,
        summary: output.summary,
        sourceSummary: output.sourceSummary,
      } satisfies Snapshot;
    } else if (data.type === "clear" || data.type === "invalidate") {
      stored = undefined;
      if (data.type === "clear") {
        source?.batch?.free();
        source = undefined;
      }
      result = null;
    } else {
      if (!stored || stored.token !== data.token)
        fail("stale_snapshot", "/snapshotToken");
      if (data.type === "export")
        result = { resultJson: stored.raw, requestJson: stored.request };
      else if (data.type === "window") {
        if (
          !Number.isSafeInteger(data.start) ||
          data.start < 0 ||
          !Number.isSafeInteger(data.count) ||
          data.count < 1 ||
          data.count > 200
        )
          fail("invalid_input", "/window");
        result = Array.from(
          {
            length: Math.min(
              data.count,
              Math.max(0, stored.output.raw.length - data.start),
            ),
          },
          (_, offset) => point(data.start + offset),
        );
      } else {
        if (
          !Number.isSafeInteger(data.index) ||
          data.index < 0 ||
          data.index >= stored.output.raw.length
        )
          fail("invalid_input", "/index");
        result = point(data.index);
      }
    }
    self.postMessage({ id: data.id, result });
  } catch (error) {
    self.postMessage({ id: data.id, error: nativeError(error) });
  }
};
