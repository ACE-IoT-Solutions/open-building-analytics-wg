/// <reference lib="webworker" />
import init, {
  list_rules,
  ensure_native,
  describe,
  run,
  run_source,
  source_utc_seconds,
  apar_utc_seconds,
  run_apar,
} from "../../pkg/oba_wasm";
import type { EngineRequest, RuleOutput } from "../lib/runtime";
const ready = init();
let sourceRules: Set<string> | undefined;
let aparRules: Set<string> | undefined;
self.onmessage = async ({ data }: MessageEvent<EngineRequest>) => {
  try {
    await ready;
    let result: unknown;
    if (data.type === "list") result = list_rules();
    else if (data.type === "describe") result = describe(data.ruleId!);
    else {
      if (!data.ruleId) throw new Error("Run needs rule id and input");
      ensure_native(data.ruleId);
      if (!data.input) throw new Error("Run needs rule id and input");
      sourceRules ||= new Set(
        (list_rules() as { id: string; pipeline: { profile?: unknown } }[])
          .filter((card) => card.pipeline.profile)
          .map((card) => card.id),
      );
      const evaluate = sourceRules.has(data.ruleId) ? run_source : run;
      aparRules ||= new Set(
        (list_rules() as { id: string; pipeline: { apar?: unknown } }[])
          .filter((card) => card.pipeline.apar)
          .map((card) => card.id),
      );
      const timestamps = data.input.timestampsUtc
        ? aparRules.has(data.ruleId)
          ? apar_utc_seconds(data.input.timestampsUtc)
          : source_utc_seconds(data.input.timestampsUtc)
        : data.input.timestamps;
      result = aparRules.has(data.ruleId)
        ? run_apar(
            data.ruleId,
            timestamps,
            data.input.columns,
            data.params || {},
            data.aparBinding,
            data.input.equipmentIds,
          )
        : evaluate(
            data.ruleId,
            timestamps,
            data.input.columns,
            data.params || {},
            data.input.equipmentIds,
          );
    }
    const transfers: Transferable[] = [];
    if (data.type === "run") {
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
    self.postMessage({ requestId: data.requestId, result }, transfers);
  } catch (error) {
    self.postMessage({ requestId: data.requestId, error: String(error) });
  }
};
