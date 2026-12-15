import { AparRetainedTransport } from "./apar-retained-transport";
import type { Summary } from "./generated/rust";

export interface RuleInput {
  timestamps: Float64Array;
  columns: Record<string, Float64Array>;
  timestampsUtc?: string[];
  equipmentIds?: string[];
}
export type AparBinding =
  import("./generated/cards").HttpsOpenBuildingAnalyticsOrgSpecAparBindingSchemaJson;
export type ScreeningBinding =
  import("./generated/cards").SourceScreeningCase["screeningBinding"];
export type ScreeningSourceSummary = NonNullable<
  import("./generated/cards").SourceScreeningExpected["sourceSummary"]
>;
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
  sourceSummary?: SourceSummary | ScreeningSourceSummary | null;
  sourceExecution?: SourceExecution;
}
export interface EngineRequest {
  requestId: number;
  type: "list" | "describe" | "run" | "run-retained";
  inputToken?: string;
  ruleId?: string;
  input?: RuleInput;
  params?: Record<string, number>;
  aparBinding?: AparBinding;
  screeningBinding?: ScreeningBinding;
}
export interface EngineResponse {
  requestId: number;
  result?: unknown;
  error?: string;
  errorCode?: string;
  inputToken?: string;
}
export class Engine {
  private worker = new Worker(
    new URL("../workers/engine.worker.ts", import.meta.url),
    { type: "module" },
  );
  private nextId = 0;
  private pending = new Map<
    number,
    {
      resolve: (result: EngineResponse) => void;
      reject: (error: Error) => void;
    }
  >();
  private aparTransport = new AparRetainedTransport((request) =>
    this.reply(request),
  );
  constructor() {
    this.worker.onmessage = ({ data }: MessageEvent<EngineResponse>) => {
      const pending = this.pending.get(data.requestId);
      if (!pending) return;
      this.pending.delete(data.requestId);
      pending.resolve(data);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
  }
  private fail(error: Error) {
    this.aparTransport.clear();
    for (const pending of this.pending.values()) pending.reject(error);
    this.pending.clear();
  }
  private reply(
    request: Omit<EngineRequest, "requestId">,
  ): Promise<EngineResponse> {
    const requestId = ++this.nextId;
    return new Promise((resolve, reject) => {
      this.pending.set(requestId, { resolve, reject });
      this.worker.postMessage({ ...request, requestId });
    });
  }
  async request(request: Omit<EngineRequest, "requestId">): Promise<unknown> {
    const reply = await this.reply(request);
    if (reply.error) throw new Error(reply.error);
    return reply.result;
  }
  async run(
    ruleId: string,
    input: RuleInput,
    params: Record<string, number>,
    aparBinding?: AparBinding,
    screeningBinding?: ScreeningBinding,
  ): Promise<RuleOutput> {
    if (ruleId.startsWith("apar.") && screeningBinding == null)
      return this.aparTransport.run(ruleId, input, params, aparBinding);
    return (await this.request({
      type: "run",
      ruleId,
      input,
      params,
      aparBinding,
      screeningBinding,
    })) as RuleOutput;
  }
  close() {
    this.aparTransport.dispose();
    this.worker.terminate();
    this.fail(new Error("Engine closed"));
  }
}
