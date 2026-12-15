/// <reference lib="webworker" />
import init, {
  list_rules,
  ensure_native,
  describe,
  run,
  run_source,
  run_screening,
  source_utc_seconds,
  apar_utc_seconds,
  AparBatch,
} from "../../pkg/oba_wasm";
import type { EngineRequest, RuleOutput } from "../lib/runtime";
import { AparTransportCache } from "./apar-transport-cache";
const ready = init();
const aparTransport = new AparTransportCache(
  (id, timestamps, columns, equipmentIds) =>
    new AparBatch(id, timestamps, columns, equipmentIds),
  apar_utc_seconds,
);
let sourceRules: Set<string> | undefined;
let aparRules: Set<string> | undefined;
let aircxRules: Set<string> | undefined;
let screeningRules: Set<string> | undefined;
const aparSession = crypto.randomUUID();
let aparSequence = 0;
let aparInputToken: string | undefined;
self.onmessage = async ({ data }: MessageEvent<EngineRequest>) => {
  try {
    await ready;
    let result: unknown;
    let inputToken: string | undefined;
    if (data.type === "list") result = list_rules();
    else if (data.type === "describe") result = describe(data.ruleId!);
    else {
      if (!data.ruleId) throw new Error("Run needs rule id and input");
      ensure_native(data.ruleId);
      if (!aparRules) {
        const cards = list_rules() as {
          id: string;
          pipeline: { apar?: unknown; aircx?: unknown };
        }[];
        aparRules = new Set(
          cards.filter((card) => card.pipeline.apar).map((card) => card.id),
        );
        aircxRules = new Set(
          cards.filter((card) => card.pipeline.aircx).map((card) => card.id),
        );
      }
      if (aircxRules?.has(data.ruleId))
        throw new Error(
          "batch_only: use the dedicated completed-window C6 workspace with explicit aircx_binding",
        );
      if (data.type !== "run-retained" && aparRules.has(data.ruleId))
        aparInputToken = undefined;
      screeningRules ||= new Set(
        (
          list_rules() as {
            id: string;
            pipeline: { sourceScreening?: unknown };
          }[]
        )
          .filter((card) => card.pipeline.sourceScreening)
          .map((card) => card.id),
      );
      if (data.screeningBinding != null && !screeningRules.has(data.ruleId))
        throw new Error(
          "invalid_binding at /screening_binding: binding is only valid for sourceScreening",
        );
      if (data.type !== "run-retained" && !data.input)
        throw new Error("Run needs rule id and input");
      sourceRules ||= new Set(
        (list_rules() as { id: string; pipeline: { profile?: unknown } }[])
          .filter((card) => card.pipeline.profile)
          .map((card) => card.id),
      );
      const evaluate = sourceRules.has(data.ruleId) ? run_source : run;
      if (data.type === "run-retained") {
        if (
          !aparRules.has(data.ruleId) ||
          typeof data.inputToken !== "string" ||
          data.inputToken !== aparInputToken
        ) {
          self.postMessage({
            requestId: data.requestId,
            error: "Unknown or stale APAR input token",
            errorCode: "stale_apar_input",
          });
          return;
        }
        result = aparTransport.runRetained(
          data.ruleId,
          data.params || {},
          data.aparBinding,
        );
        inputToken = aparInputToken;
      } else if (screeningRules.has(data.ruleId)) {
        result = run_screening(
          data.ruleId,
          data.input!.timestamps,
          data.input!.columns,
          data.params ?? {},
          data.screeningBinding,
          data.input!.equipmentIds,
          data.input!.timestampsUtc,
          data.aparBinding,
        );
      } else if (aparRules.has(data.ruleId)) {
        result = aparTransport.run(
          data.ruleId,
          data.input!,
          data.params || {},
          data.aparBinding,
        );
        inputToken = aparInputToken = `${aparSession}:${++aparSequence}`;
      } else {
        const timestamps = data.input!.timestampsUtc
          ? source_utc_seconds(data.input!.timestampsUtc)
          : data.input!.timestamps;
        result = evaluate(
          data.ruleId,
          timestamps,
          data.input!.columns,
          data.params || {},
          data.input!.equipmentIds,
        );
      }
    }
    const transfers: Transferable[] = [];
    if (data.type === "run" || data.type === "run-retained") {
      const output = result as RuleOutput;
      transfers.push(
        output.raw.buffer as ArrayBuffer,
        output.confirmed.buffer as ArrayBuffer,
      );
      for (const values of Object.values(output.diagnostics || {}))
        transfers.push(values.buffer as ArrayBuffer);
      for (const values of Object.values(output.timeline || {}))
        transfers.push(values.buffer as ArrayBuffer);
    }
    // APAR series occupy disjoint ranges in two owned buffers; transfer each once.
    self.postMessage(
      {
        requestId: data.requestId,
        result,
        ...(inputToken ? { inputToken } : {}),
      },
      aparRules?.has(data.ruleId || "") ? [...new Set(transfers)] : transfers,
    );
  } catch (error) {
    self.postMessage({ requestId: data.requestId, error: String(error) });
  }
};
