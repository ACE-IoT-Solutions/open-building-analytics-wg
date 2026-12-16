import type { VpaccNativeResult } from "../generated/cards";
export type Output = Exclude<VpaccNativeResult, { error: unknown }>;
export interface Row {
  index: number;
  timestamp: unknown;
  raw: boolean | null;
  confirmed: boolean | null;
  error: number | null;
  normalizedScore: number | null;
  upperCusum: number;
  lowerCusum: number;
  rowReason: Output["diagnostics"]["rowReason"][number];
  resetReasons: string[];
  occupiedState: string;
  occupiedElapsedMicroseconds: string | null;
  upperCrossing: boolean;
  lowerCrossing: boolean;
}
export interface View {
  start: number;
  rows: Row[];
}
export interface Snapshot {
  token: string;
  count: number;
  policyId: Output["policyId"];
  summary: Output["summary"];
  statistics: Record<string, number>;
  limits: { upper: number; lower: number } | null;
  view?: View;
}
export type Command =
  | { type: "boot"; ruleId: string }
  | {
      type: "evaluate";
      ruleId: string;
      requestJson: string;
      viewIndex?: number;
    }
  | {
      type: "fragments";
      ruleId: string;
      frameJson: string;
      bindingJson: string;
      paramsJson: string;
      viewIndex?: number;
    }
  | {
      type: "csv";
      ruleId: string;
      bytes: ArrayBuffer;
      bindingJson: string;
      paramsJson: string;
      viewIndex?: number;
    }
  | {
      type: "parameters";
      ruleId: string;
      paramsJson: string;
      viewIndex?: number;
    }
  | { type: "window"; token: string; start: number; count: number }
  | { type: "export"; token: string }
  | { type: "clear" }
  | { type: "invalidate" };
export type Request = Command & { id: number };
export interface Reply {
  id: number;
  result?: unknown;
  error?: { code: string; path: string; nativeJson?: string };
}
