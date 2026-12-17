/// <reference lib="webworker" />
import init, {
  preflight_chilled_water,
  run_chilled_water,
} from "../../pkg/oba_wasm";
import { PROFILE_ID, type Command } from "../lib/chilled-water/protocol";
import { ChilledWaterResultStore } from "../lib/chilled-water/result-store";
import { envelope } from "../lib/chilled-water/response";
import { rpcFailure } from "../lib/chilled-water/transport-error";

const ready = init();
void ready.catch(() => {}); // Boot still observes rejection; avoid an unhandled early load failure.
const store = new ChilledWaterResultStore();
function preflight(profile: string, rule: string) {
  if (profile !== PROFILE_ID)
    throw {
      code: "rpc_profile",
      message: "Unknown CHW aggregate profile selector.",
    };
  const nativeJson = preflight_chilled_water(rule);
  if (nativeJson === "{}") return;
  const native = envelope(nativeJson);
  if ("error" in native) throw { ...native.error, nativeJson };
  throw {
    code: "worker_transport",
    message: "Invalid native preflight response.",
  };
}
self.onmessage = async ({ data }: MessageEvent<Command & { id: number }>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "clear") {
      store.release();
      result = null;
    } else if (data.type === "boot") {
      store.release();
      preflight(data.profileId, data.ruleId);
      result = { ready: true };
    } else if (data.type === "evaluate") {
      store.release();
      preflight(data.profileId, data.ruleId);
      // Admission precedes request inspection/copying. Never decode or re-encode JSON input.
      const request = data.request;
      if (typeof request !== "string" && !(request instanceof Uint8Array)) {
        const nativeJson = run_chilled_water(data.ruleId, request);
        throw {
          code: "rpc_request",
          message: "Expected original text or Uint8Array bytes.",
          nativeJson,
        };
      }
      const owned = typeof request === "string" ? request : request.slice();
      const nativeJson = run_chilled_water(data.ruleId, owned);
      result = store.retain(owned, nativeJson);
    } else if (data.type === "window") {
      result = store.window(data.token, data.start, data.count);
    } else if (data.type === "export") {
      result = store.export(data.token);
    } else {
      throw {
        code: "worker_transport",
        message: "Unknown CHW aggregate command.",
      };
    }
    self.postMessage({ id: data.id, result });
  } catch (error) {
    store.release();
    self.postMessage({ id: data.id, error: rpcFailure(error) });
  }
};
