/** Aggregate-only Level 1 transport. Requests are never decoded into JS numbers. */
export const PROFILE_ID = "openfdd-minimum-oa-postgres-16b34032-v1";
export const RULE_ID = "openfdd.oa-1";
export const OUTPUT_ID = "oba-openfdd-minimum-oa-aggregate-v1";
export const AUTHORITY_ID = "oba-openfdd-oa1-hand-source-20261216-v1";
export interface Aggregate {
  equipment_id: string;
  fault_hours: string | null;
  covered_hours: string | null;
  active_hours: string | null;
  fault_pct: string | null;
}
export type Envelope =
  | { profileId: string; equipmentId: string; aggregate: Aggregate | null }
  | {
      profileId: string;
      ruleId: string;
      error: {
        code: string;
        path: string;
        message: string;
        sourceSqlState: string | null;
      };
    };
export interface Snapshot {
  token: string | null;
  resultJson: string;
}
export type Command =
  | { type: "boot"; ruleId: string; profileId: string }
  | { type: "evaluate"; ruleId: string; profileId: string; request: unknown }
  | { type: "export"; token: string }
  | { type: "clear" };
export interface Reply {
  id: number;
  result?: unknown;
  error?: { code: string; message: string; nativeJson?: string };
}
