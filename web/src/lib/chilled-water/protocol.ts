/** CHW aggregates preserve decimal text and separate physical/source identities. */
export const PROFILE_ID = "openfdd-chw-low-dt-postgres-16b34032-v1";
export const RULE_ID = "openfdd.chw-1";
export interface Aggregate {
  equipment_id: string | null;
  fault_hours: string | null;
  covered_hours: string;
  active_hours: string;
  fault_pct: string | null;
}
export interface Group {
  equipmentId: string;
  sourceEquipmentId: string | null;
  aggregate: Aggregate;
}
export interface NativeError {
  code: string;
  path: string;
  message: string;
  sqlState?: "22003";
}
export type Envelope =
  | { profileId: string; equipmentId: string; aggregate: Aggregate | null }
  | { profileId: string; groups: Group[] }
  | { profileId: string; ruleId: string; error: NativeError };
export interface Snapshot {
  token: string;
  mode: "bound" | "batch" | "refusal";
  total: number;
  equipmentId?: string;
  error?: NativeError;
}
export interface Window extends Snapshot {
  start: number;
  groups: Group[];
}
export type Command =
  | { type: "boot"; ruleId: string; profileId: string }
  | {
      type: "evaluate";
      ruleId: string;
      profileId: string;
      request: string | Uint8Array;
    }
  | { type: "window"; token: string; start: number; count: number }
  | { type: "export"; token: string }
  | { type: "clear" };
export interface Reply {
  id: number;
  result?: unknown;
  error?: { code: string; message: string; nativeJson?: string };
}
