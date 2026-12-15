/// <reference lib="webworker" />
import init, { preflight_economizer, run_economizer } from "../../pkg/oba_wasm";
import type {
  Output,
  Request,
  Snapshot,
  Reply,
} from "../lib/economizer/protocol";
import { configJson, csvFrame, requestJson } from "../lib/economizer/transport";
const ready = init();
const session = crypto.randomUUID();
let sequence = 0;
let stored:
  { token: string; raw: string; request: string; output: Output } | undefined;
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
    } else if (data.type === "evaluate" || data.type === "csv") {
      stored = undefined;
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
          if (data.weatherBytes !== undefined)
            weather = csvFrame(data.weatherBytes, data.weatherClock);
        } catch (error) {
          fail("invalid_input", "/input/csv", String(error));
        }
        request = requestJson(
          frame,
          data.bindingJson,
          data.paramsJson,
          weather,
        );
      } else request = data.requestJson;
      const raw = run_economizer(data.ruleId, request);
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
      stored = { token, raw, request, output };
      result = {
        token,
        count: output.raw.length,
        profileId: output.profileId,
        summary: output.summary,
        sourceSummary: output.sourceSummary,
      } satisfies Snapshot;
    } else if (data.type === "clear") {
      stored = undefined;
      result = null;
    } else {
      if (!stored || stored.token !== data.token)
        fail("stale_snapshot", "/snapshotToken");
      if (data.type === "export")
        result = { resultJson: stored.raw, requestJson: stored.request };
      else {
        if (
          !Number.isSafeInteger(data.index) ||
          data.index < 0 ||
          data.index >= stored.output.raw.length
        )
          fail("invalid_input", "/index");
        result = [
          stored.output.raw[data.index],
          stored.output.confirmed[data.index],
        ];
      }
    }
    self.postMessage({ id: data.id, result });
  } catch (error) {
    self.postMessage({ id: data.id, error: nativeError(error) });
  }
};
