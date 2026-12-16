import type { ResetTrimNativeResult_Success as Output } from "../generated/cards";
export type { Output };
export type Section = "timeline" | "source_summary";
export interface Page {
  start: number;
  rows: (Output["timeline"][number] | Output["source_summary"][number])[];
}
export interface Snapshot {
  token: string;
  timelineCount: number;
  summaryCount: number;
  timeline: Page;
  summary: Page;
}
export type Command =
  | { type: "boot"; ruleId: string }
  | { type: "evaluate"; ruleId: string; requestJson: string; index?: number }
  | {
      type: "window";
      token: string;
      section: Section;
      start: number;
      count: number;
    }
  | { type: "export"; token: string }
  | { type: "clear" }
  | { type: "invalidate" };
export interface Reply {
  id: number;
  result?: unknown;
  error?: {
    code: string;
    path: string;
    sqlstate?: string;
    nativeJson?: string;
  };
}
