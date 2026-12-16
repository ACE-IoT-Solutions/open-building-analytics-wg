/// <reference lib="webworker" />
import init, {
  preflight_schedule_runtime,
  run_schedule_runtime,
} from "../../pkg/oba_wasm";
import type { Request, Snapshot } from "../lib/schedule-runtime/protocol";
const ready = init();
const session = crypto.randomUUID();
let sequence = 0;
let stored:
  | {
      token: string;
      requestJson: string;
      resultJson: string;
      output: { trace: Record<string, unknown[]> };
    }
  | undefined;
function fail(kind: string, path: string, message: string): never {
  throw { error: { kind, path, message } };
}
function checked(raw: string) {
  const output = JSON.parse(raw);
  if (output.error) throw output;
  return output;
}
self.onmessage = async ({ data }: MessageEvent<Request>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "clear") {
      stored = undefined;
      result = null;
    } else if (data.type === "boot") {
      stored = undefined;
      checked(preflight_schedule_runtime(data.ruleId));
      result = { ready: true };
    } else if (data.type === "evaluate") {
      stored = undefined;
      // Native capability refusal precedes even reading requestJson.
      checked(preflight_schedule_runtime(data.ruleId));
      const resultJson = run_schedule_runtime(data.ruleId, data.requestJson);
      const output = checked(resultJson);
      const token = `${session}:${++sequence}`;
      stored = {
        token,
        requestJson: data.requestJson as string,
        resultJson,
        output,
      };
      result = {
        token,
        profile: output.profile,
        ruleId: output.ruleId,
        equipmentId: output.equipmentId,
        summary: output.summary,
        fields: Object.keys(output.trace),
        count: output.trace.timestampUtc.length,
      } satisfies Snapshot;
    } else {
      const active = stored;
      if (!active || data.token !== active.token)
        fail("stale_snapshot", "/token", "Snapshot has been released.");
      if (data.type === "export")
        result = {
          requestJson: active.requestJson,
          resultJson: active.resultJson,
        };
      else if (data.type === "read") {
        if (!Number.isSafeInteger(data.offset) || data.offset < 0)
          fail(
            "request_shape",
            "/offset",
            "Offset must be a nonnegative integer.",
          );
        result = Object.fromEntries(
          Object.entries(active.output.trace).map(([field, values]) => [
            field,
            values.slice(data.offset, data.offset + 200),
          ]),
        );
      }
    }
    self.postMessage({ id: data.id, result });
  } catch (failure) {
    stored = undefined;
    const error =
      failure && typeof failure === "object" && "error" in failure
        ? failure.error
        : {
            kind: "worker_transport",
            path: "/worker",
            message: String(failure),
          };
    self.postMessage({ id: data.id, error });
  }
};
