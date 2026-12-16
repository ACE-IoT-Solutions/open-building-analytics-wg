/// <reference lib="webworker" />
import init, {
  preflight_unitary_fcu,
  evaluate_unitary_fcu_owned,
  type UnitaryFcuResult,
} from "../../pkg/oba_wasm";
import type { Command, Reply, Snapshot } from "../lib/unitary-fcu/protocol";
const ready = init(),
  session = crypto.randomUUID();
let sequence = 0;
let stored:
  { token: string; requestJson: string; owner: UnitaryFcuResult } | undefined;
function release() {
  const previous = stored;
  stored = undefined;
  previous?.owner.free();
}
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

function failure(error: unknown): NonNullable<Reply["error"]> {
  if (typeof error === "string") {
    try {
      const value = JSON.parse(error);
      if (value.error) return { ...value.error, nativeJson: error };
      if (value && typeof value === "object" && "code" in value) return value;
    } catch {
      /* Non-native exceptions retain the historical transport wrapper. */
    }
  }
  return error && typeof error === "object" && "code" in error
    ? (error as NonNullable<Reply["error"]>)
    : { code: "worker_transport", path: "/worker", message: String(error) };
}
self.onmessage = async ({ data }: MessageEvent<Command & { id: number }>) => {
  let local: UnitaryFcuResult | undefined;
  try {
    await ready;
    let result: unknown;
    if (data.type === "clear") {
      release();
      result = null;
    } else if (data.type === "boot") {
      release();
      checked(preflight_unitary_fcu(data.ruleId));
      result = { ready: true };
    } else if (data.type === "evaluate") {
      release();
      checked(preflight_unitary_fcu(data.ruleId));
      originalText(data.requestJson);
      local = evaluate_unitary_fcu_owned(data.ruleId, data.requestJson);
      const bounded = checked(local.snapshot_json());
      if (typeof data.requestJson !== "string")
        fail(
          "worker_transport",
          "/requestJson",
          "Native success requires literal JSON text.",
        );
      const token = `${session}:${++sequence}`;
      stored = { token, requestJson: data.requestJson, owner: local };
      local = undefined;
      result = { token, ...bounded } satisfies Snapshot;
    } else {
      if (!stored || stored.token !== data.token)
        fail("stale_snapshot", "/token", "Snapshot has been released.");
      result =
        data.type === "export"
          ? {
              requestJson: stored.requestJson,
              resultJson: stored.owner.export_json(),
            }
          : checked(stored.owner.window_json(data.section, data.start));
    }
    self.postMessage({ id: data.id, result });
  } catch (error) {
    release();
    self.postMessage({ id: data.id, error: failure(error) });
  } finally {
    local?.free();
  }
};
