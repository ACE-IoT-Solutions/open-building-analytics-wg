/// <reference lib="webworker" />
import init, { ResetTrimBatch, run_reset_trim } from "../../pkg/oba_wasm";
import type {
  Command,
  Output,
  Page,
  Reply,
  Section,
  Snapshot,
} from "../lib/resetTrim/protocol";
import { Utf8InputBuffer } from "../lib/resetTrim/utf8";
const inputBuffer = new Utf8InputBuffer();
const ready = init(),
  session = crypto.randomUUID();
let counter = 0;
let batch: ResetTrimBatch | undefined;
let stored: { token: string; raw: string; output: Output } | undefined;
function refused(code: string, path: string): never {
  throw { code, path };
}
function native(id: string, text: string, retained = false): string {
  try {
    if (!retained) return run_reset_trim(id, text);
    batch ||= new ResetTrimBatch(id);
    return typeof text === "string"
      ? batch.run_utf8(id, inputBuffer.encode(text))
      : batch.run(id, text);
  } catch (value) {
    if (typeof value === "string") {
      const parsed = JSON.parse(value);
      if (parsed.error) throw { ...parsed.error, nativeJson: value };
    }
    throw value;
  }
}
function available(id: string) {
  try {
    native(id, "{}");
  } catch (value) {
    const error = value as { code?: string; path?: string };
    if (error.code !== "shape" || error.path !== "") throw value;
  }
}
function page(section: Section, start: number, count: number): Page {
  if (!stored) refused("stale_snapshot", "/token");
  if (
    !Number.isSafeInteger(start) ||
    start < 0 ||
    !Number.isSafeInteger(count) ||
    count < 1 ||
    count > 200
  )
    refused("invalid_window", "/window");
  return { start, rows: stored.output[section].slice(start, start + count) };
}
self.onmessage = async ({ data }: MessageEvent<Command & { id: number }>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "boot") {
      available(data.ruleId);
      result = { ready: true };
    } else if (data.type === "invalidate") {
      stored = undefined;
      result = null;
    } else if (data.type === "clear") {
      inputBuffer.clear();
      stored = undefined;
      batch?.free();
      batch = undefined;
      result = null;
    } else if (data.type === "evaluate") {
      stored = undefined;
      available(data.ruleId);
      const raw = native(data.ruleId, data.requestJson, true),
        output: Output = JSON.parse(raw);
      if (Object.keys(output).sort().join(",") !== "source_summary,timeline")
        refused("invalid_native_response", "");
      const token = `${session}:${++counter}`;
      stored = { token, raw, output };
      const snapshot: Snapshot = {
        token,
        timelineCount: output.timeline.length,
        summaryCount: output.source_summary.length,
        timeline: page("timeline", data.index ?? 0, 200),
        summary: page("source_summary", 0, 200),
      };
      result = snapshot;
    } else {
      if (!stored || stored.token !== data.token)
        refused("stale_snapshot", "/token");
      result =
        data.type === "export"
          ? { resultJson: stored.raw }
          : page(data.section, data.start, data.count);
    }
    self.postMessage({ id: data.id, result });
  } catch (value) {
    inputBuffer.clear();
    if (data.type === "evaluate") {
      batch?.free();
      batch = undefined;
    }
    const error = value as NonNullable<Reply["error"]>;
    self.postMessage({
      id: data.id,
      error: {
        code: error.code || "worker_error",
        path: error.path || "",
        ...(error.sqlstate ? { sqlstate: error.sqlstate } : {}),
        ...(error.nativeJson ? { nativeJson: error.nativeJson } : {}),
      },
    });
  }
};
