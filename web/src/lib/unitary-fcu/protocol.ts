/** Display-only views of the pinned FCU wire schema. Exact serialization stays in the worker. */
export type Section = "rows" | "segments";
export interface Page {
  start: number;
  rows: Record<string, unknown>[];
}
export interface Snapshot {
  token: string;
  metadata: Record<string, unknown>;
  summary: Record<string, unknown>;
  rowCount: number;
  segmentCount: number;
  rowFields: string[];
  segmentFields: string[];
  rows: Page;
  segments: Page;
}
export type Command =
  | { type: "boot"; ruleId: string }
  | { type: "evaluate"; ruleId: string; requestJson: unknown }
  | { type: "window"; token: string; section: Section; start: number }
  | { type: "export"; token: string }
  | { type: "clear" };
export interface Reply {
  id: number;
  result?: unknown;
  error?: { code: string; path: string; message: string; nativeJson?: string };
}
