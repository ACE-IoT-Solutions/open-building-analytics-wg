/** Read pinned authority only; no candidate evaluator generates answers. */
import { readFileSync } from "node:fs";
export interface NativeResponse {
  transportId: string;
  policyId: string;
  ruleId: string;
  equipmentId: string;
  result: {
    policyId: string;
    summary: Record<string, unknown>;
    raw: unknown[];
    unsuppressedConfirmed: unknown[];
    confirmed: unknown[];
  };
  trace: {
    timestampUtc: string[];
    state: unknown[];
    transitionCount: unknown[];
    rawReason: unknown[];
    operatorSuppression: unknown[];
    heldSeconds: unknown[];
    processedMeans: Record<string, unknown[]>;
    segments: Record<string, unknown>[];
  };
}
export interface SZVAVCase {
  id: string;
  ruleId: string;
  request: string;
  expected: NativeResponse;
  nativeRaw: string;
}
if (!process.env.SZVAV_INPUTS)
  throw new Error(
    "SZVAV_INPUTS must name source-pinned 253 inputs with installed native byte baseline",
  );
export const szvavCases = JSON.parse(
  readFileSync(process.env.SZVAV_INPUTS, "utf8"),
) as SZVAVCase[];
export const szvavIds = [...Array(14)].map(
  (_, i) => `g36.szvav.fc${String(i + 2).padStart(2, "0")}`,
);
