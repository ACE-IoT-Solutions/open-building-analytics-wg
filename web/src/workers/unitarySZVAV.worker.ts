/// <reference lib="webworker" />
import init, {
  preflight_unitary_szvav,
  evaluate_unitary_szvav_owned,
  type UnitarySzvavResult,
} from "../../pkg/oba_wasm";
import type { Command, Reply, Snapshot } from "../lib/unitary-szvav/protocol";
import { PROFILE_ID } from "../lib/unitary-szvav/protocol";
const ready = init(),
  session = crypto.randomUUID();
let sequence = 0;
let stored:
  { token: string; requestJson: string; owner: UnitarySzvavResult } | undefined;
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
  let local: UnitarySzvavResult | undefined;
  try {
    await ready;
    let result: unknown;
    if (data.type === "clear") {
      release();
      result = null;
    } else if (data.type === "boot") {
      release();
      if (data.profileId !== PROFILE_ID)
        fail("rpc_profile", "/profileId", "Unknown worker profile selector.");
      checked(preflight_unitary_szvav(data.ruleId));
      result = { ready: true };
    } else if (data.type === "evaluate") {
      release();
      if (data.profileId !== PROFILE_ID)
        fail("rpc_profile", "/profileId", "Unknown worker profile selector.");
      checked(preflight_unitary_szvav(data.ruleId));
      local = evaluate_unitary_szvav_owned(data.ruleId, data.requestJson);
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
      if (data.type !== "export" && data.type !== "window")
        fail("worker_transport", "/type", "Unknown worker command.");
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
