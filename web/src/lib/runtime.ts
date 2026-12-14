import type { Summary } from "./generated/rust";

export interface RuleInput {
  timestamps: Float64Array;
  columns: Record<string, Float64Array>;
  timestampsUtc?: string[];
  equipmentIds?: string[];
}
export type AparBinding =
  import("./generated/cards").HttpsOpenBuildingAnalyticsOrgSpecAparBindingSchemaJson;
export interface SourceExecution {
  version: string;
  clockMicroseconds: string[];
  wireParameters: Record<
    string,
    { value: number; literalText: string; literalKind: string }
  >;
  explicitCanonicalOverrideKeys: string[];
  explicitWireOverrideKeys: string[];
  fixedSourceLiterals: Record<string, number>;
  operandProvenance: Record<string, string[]>;
  suppression: Record<string, number | boolean | null>;
  heldTotalsMicroseconds: Record<string, string>;
  [key: string]: unknown;
}
export interface SourceSummary {
  faultHours: string | null;
  coveredHours: string | null;
  activeHours: string | null;
  faultPercent: string | null;
}
export interface RuleOutput {
  raw: Int8Array;
  confirmed: Int8Array;
  diagnostics: Record<string, Float64Array>;
  timeline: { timestamps: Float64Array; raw: Int8Array; confirmed: Int8Array };
  summary: Summary;
  profileId?: string;
  sourceSummary?: SourceSummary | null;
  sourceExecution?: SourceExecution;
}
export interface EngineRequest {
  requestId: number;
  type: "list" | "describe" | "run";
  ruleId?: string;
  input?: RuleInput;
  params?: Record<string, number>;
  aparBinding?: AparBinding;
}
export interface EngineResponse {
  requestId: number;
  result?: unknown;
  error?: string;
}
export class Engine {
  private worker = new Worker(
    new URL("../workers/engine.worker.ts", import.meta.url),
    { type: "module" },
  );
  private nextId = 0;
  private pending = new Map<
    number,
    { resolve: (result: unknown) => void; reject: (error: Error) => void }
  >();
  constructor() {
    this.worker.onmessage = ({ data }: MessageEvent<EngineResponse>) => {
      const pending = this.pending.get(data.requestId);
      if (!pending) return;
      this.pending.delete(data.requestId);
      if (data.error) pending.reject(new Error(data.error));
      else pending.resolve(data.result);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
  }
  private fail(error: Error) {
    for (const pending of this.pending.values()) pending.reject(error);
    this.pending.clear();
  }
  request(request: Omit<EngineRequest, "requestId">): Promise<unknown> {
    const requestId = ++this.nextId;
    return new Promise((resolve, reject) => {
      this.pending.set(requestId, { resolve, reject });
      this.worker.postMessage({ ...request, requestId });
    });
  }
  async run(
    ruleId: string,
    input: RuleInput,
    params: Record<string, number>,
    aparBinding?: AparBinding,
  ): Promise<RuleOutput> {
    return (await this.request({
      type: "run",
      ruleId,
      input,
      params,
      aparBinding,
    })) as RuleOutput;
  }
  close() {
    this.worker.terminate();
    this.fail(new Error("Engine closed"));
  }
}
