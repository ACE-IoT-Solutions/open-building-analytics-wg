import type { EconomizerExpected } from "../generated/cards";
export type Output = Exclude<EconomizerExpected, { error: unknown }>;
export interface Snapshot {
  token: string;
  view?: { start: number; rows: Observation[] };
  count: number;
  inputColumns: string[];
  profileId: Output["profileId"];
  summary: Output["summary"];
  sourceSummary: Output["sourceSummary"];
}
export interface Observation {
  index: number;
  timestamp: unknown;
  values: Record<string, unknown>;
  equipmentId?: string;
  raw: boolean;
  confirmed: boolean;
}
export type Command =
  | { type: "boot"; ruleId: string }
  | { type: "evaluate"; ruleId: string; requestJson: string }
  | {
      type: "csv";
      ruleId: string;
      bytes: ArrayBuffer;
      clock: string;
      identity: string;
      bindingJson: string;
      paramsJson: string;
      weatherBytes?: ArrayBuffer;
      weatherClock: string;
      viewIndex?: number;
    }
  | {
      type: "parameters";
      ruleId: string;
      paramsJson: string;
      viewIndex?: number;
    }
  | { type: "invalidate" }
  | { type: "window"; token: string; start: number; count: number }
  | { type: "clear" }
  | { type: "export"; token: string }
  | { type: "read"; token: string; index: number };
export type Request = Command & { id: number };
export interface Reply {
  id: number;
  result?: unknown;
  error?: { code: string; path: string; message?: string; sqlstate?: string };
}
