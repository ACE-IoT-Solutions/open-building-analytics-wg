/// <reference lib="webworker" />
import init, { preflight_aircx, run_aircx } from "../../pkg/oba_wasm";
import {
  collections,
  type AircxOutput,
  type AircxRequest,
  type AircxSnapshot,
} from "../lib/aircx/protocol";
import { csvFrame, requestJson } from "../lib/aircx/transport";
const ready = init();
const session = crypto.randomUUID();
let sequence = 0;
let stored:
  | { token: string; raw: string; requestJson: string; output: AircxOutput }
  | undefined;
function fail(code: string, path: string): never {
  throw { error: { code, path } };
}

function nativeError(value: unknown): {
  code: string;
  path: string;
  message?: string;
} {
  let parsed: unknown = value;
  if (typeof value === "string") {
    try {
      parsed = JSON.parse(value);
    } catch {
      /* Structural transport failure below. */
    }
  }
  if (parsed && typeof parsed === "object" && "error" in parsed) {
    const error = parsed.error;
    if (
      error &&
      typeof error === "object" &&
      "code" in error &&
      "path" in error &&
      typeof error.code === "string" &&
      typeof error.path === "string"
    )
      return { code: error.code, path: error.path };
  }
  return {
    code: "worker_transport_error",
    path: "/worker",
    message: value instanceof Error ? value.message : undefined,
  };
}
function retain(
  conditionId: string,
  raw: string,
  request: string,
): AircxSnapshot {
  const output = JSON.parse(raw);
  if (output.error) throw output;
  const keys = [
    "profileId",
    "conditionId",
    "groupId",
    "equipmentId",
    "inputCount",
    ...collections,
    "parameterEvidence",
  ];
  if (
    Object.keys(output).length !== 10 ||
    keys.some((key) => !(key in output)) ||
    output.conditionId !== conditionId ||
    collections.some((key) => !Array.isArray(output[key]))
  )
    fail("internal_output_error", "/output");
  const token = `${session}:${++sequence}`;
  stored = { token, raw, output, requestJson: request };
  return {
    token,
    profileId: output.profileId,
    conditionId: output.conditionId,
    groupId: output.groupId,
    equipmentId: output.equipmentId,
    inputCount: output.inputCount,
    counts: Object.fromEntries(
      collections.map((key) => [key, output[key].length]),
    ) as AircxSnapshot["counts"],
    parameterEvidence: output.parameterEvidence,
  };
}
self.onmessage = async ({ data }: MessageEvent<AircxRequest>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "boot") {
      preflight_aircx(data.conditionId);
      result = { ready: true };
    } else if (data.type === "evaluate" || data.type === "evaluate-csv") {
      stored = undefined;
      if (typeof data.conditionId !== "string")
        fail("invalid_shape", "/conditionId");
      preflight_aircx(data.conditionId); // Capability refusal precedes inspection of request_json.
      let request: unknown;
      if (data.type === "evaluate-csv") {
        let binding: unknown;
        try {
          binding = JSON.parse(data.bindingJson);
        } catch {
          fail("invalid_shape", "/request");
        }
        const identity =
          binding &&
          typeof binding === "object" &&
          "identityColumn" in binding &&
          typeof binding.identityColumn === "string"
            ? binding.identityColumn
            : "";
        const frame = csvFrame(
          data.bytes,
          data.clockColumn,
          data.clockKind,
          identity,
        );
        request = requestJson(
          frame.json,
          data.bindingJson,
          data.parametersJson,
        );
      } else request = data.requestJson;
      const raw = run_aircx(data.conditionId, request);
      result = retain(
        data.conditionId,
        raw,
        typeof request === "string" ? request : "",
      );
    } else if (data.type === "clear") {
      stored = undefined;
      result = null;
    } else {
      const active = stored;
      if (!active || data.token !== active.token)
        fail("stale_snapshot", "/snapshotToken");
      if (data.type === "export")
        result = { resultJson: active.raw, requestJson: active.requestJson };
      else if (data.type === "read") {
        if (
          !collections.includes(data.collection) ||
          !Number.isSafeInteger(data.index) ||
          data.index < 0 ||
          data.index >= active.output[data.collection].length
        )
          fail("invalid_shape", "/recordIndex");
        result = active.output[data.collection][data.index];
      } else fail("invalid_shape", "/request");
    }
    self.postMessage({ id: data.id, result });
  } catch (error) {
    self.postMessage({ id: data.id, error: nativeError(error) });
  }
};
