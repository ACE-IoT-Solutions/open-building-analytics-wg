import type { Summary } from "../generated/rust";
export interface Role {
  name: string;
  unit: string;
  quantityKind: string;
  optional?: boolean;
}
export interface Parameter {
  name: string;
  label: string;
  unit: string;
  default: number;
  min?: number;
  max?: number;
}
export interface Profile {
  profileId?: string;
  aparPolicyId?: string;
  screeningProfileId?: string;
  id: string;
  title: string;
  equipment: string[];
  roles: Role[];
  parameters: Parameter[];
}
export interface Binding {
  column: string;
  unit: string;
}
export interface Mapping {
  version: 1;
  equipment: string;
  timestamp: { column: string; format: "iso" | "unix" };
  roles: Record<string, Binding>;
}
export interface Job {
  id: string;
  ruleId: string;
  params: Record<string, number>;
  aparBindingText?: string;
  screeningBindingText?: string;
}
export interface Dataset {
  headers: string[];
  rowCount: number;
  preview: string[][];
  label: string;
}
export interface Result {
  id: string;
  ruleId: string;
  summary: Summary;
  samples: number;
  profileId?: string;
  sourceSummary?: import("../runtime").RuleOutput["sourceSummary"];
}
export interface Display {
  screening?: {
    profileId: string;
    summary: import("../runtime").ScreeningSourceSummary | null;
    binding: import("../runtime").ScreeningBinding;
  };
  source?: {
    profileId: string;
    execution: import("../runtime").SourceExecution;
    summary: import("../runtime").SourceSummary | null;
  };
  times: number[];
  values: number[];
  role: string;
  unit: string;
  signal: string;
  bands: { state: string; path: string }[];
  displayed: number;
  total: number;
  start: number;
  end: number;
}
export interface Evaluation {
  results: Result[];
  milliseconds: number;
  rowCount: number;
}
export interface Sample {
  id: string;
  title: string;
  bytes: ArrayBuffer;
  mapping?: Mapping;
  jobs?: Job[];
  note: string;
}
export interface Envelope {
  requestId: number;
  type: string;
  payload?: unknown;
}
