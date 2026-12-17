/// <reference lib="webworker" />
import init, { preflight_minimum_oa, run_minimum_oa } from "../../pkg/oba_wasm";
import { PROFILE_ID, type Command } from "../lib/minimum-oa/protocol";
const ready = init();
const session = crypto.randomUUID();
let sequence = 0;
let stored:
  | { token: string; request: string | Uint8Array; resultJson: string }
  | undefined;
function preflight(profileId: string, ruleId: string) {
  if (profileId !== PROFILE_ID)
    throw {
      code: "rpc_profile",
      message: "Unknown aggregate profile selector.",
    };
  const nativeJson = preflight_minimum_oa(ruleId);
  const envelope = JSON.parse(nativeJson);
  if (envelope.error) throw { ...envelope.error, nativeJson };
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
      preflight(data.profileId, data.ruleId);
      result = { ready: true };
    } else if (data.type === "evaluate") {
      stored = undefined;
      preflight(data.profileId, data.ruleId);
      // Copy only after admission; an external shared buffer cannot mutate exports.
      const request =
        data.request instanceof Uint8Array
          ? data.request.slice()
          : data.request;
      const resultJson = run_minimum_oa(data.ruleId, request);
      if (typeof request !== "string" && !(request instanceof Uint8Array)) {
        // Preserve the complete native refusal, without inventing request bytes.
        result = { token: null, resultJson };
      } else {
        const token = `${session}:${++sequence}`;
        stored = { token, request, resultJson };
        // Native refusals are complete results, not invented worker diagnostics.
        result = { token, resultJson };
      }
    } else if (data.type === "export") {
      if (!stored || data.token !== stored.token)
        throw {
          code: "stale_snapshot",
          message: "Aggregate result was released.",
        };
      result = {
        request: stored.request,
        resultJson: stored.resultJson,
      };
    } else {
      throw { code: "worker_transport", message: "Unknown aggregate command." };
    }
    self.postMessage({ id: data.id, result });
  } catch (error) {
    // Any RPC error, including a stale read, invalidates the current result.
    stored = undefined;
    self.postMessage({
      id: data.id,
      error:
        error && typeof error === "object" && "code" in error
          ? error
          : { code: "worker_transport", message: String(error) },
    });
  }
};
