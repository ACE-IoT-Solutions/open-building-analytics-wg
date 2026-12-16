/** Native values are display-only; exact numeric lexemes live in the retained JSON. */
export interface Snapshot {
  token: string;
  profile: string;
  ruleId: string;
  equipmentId: string;
  summary: unknown;
  fields: string[];
  count: number;
}
export type Command =
  | { type: "boot"; ruleId: string }
  | { type: "evaluate"; ruleId: string; requestJson: unknown }
  | { type: "read"; token: string; offset: number }
  | { type: "export"; token: string }
  | { type: "clear" };
export type Request = Command & { id: number };
export interface Reply {
  id: number;
  result?: unknown;
  error?: { kind: string; path: string; message: string };
}
