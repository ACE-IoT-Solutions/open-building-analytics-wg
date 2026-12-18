/** Diagnostic metadata only; never retain requests, results, or native owners. */
export const INSTANCE_PARAMETER = "__oba_szvav_diagnostic";
export const UUID =
  /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
export interface Event {
  sequence: number;
  instanceId: string;
  stage: string;
  rpcId: number | null;
  command: string | null;
  now: number;
  outcome?: Outcome;
}
export interface Capture {
  instanceId: string;
  events: Event[];
  overflow: number;
  errors: string[];
}
export interface Rpc {
  begin(stage: string): void;
  end(stage: string): void;
  span<T>(stage: string, call: () => T): T;
}
export interface Observer {
  capture: Capture;
  rpc(id: unknown, type: unknown): Rpc;
  mark(stage: string): void;
  load<T>(call: () => T): T;
  readyObserved(): void;
}

export type Outcome = "success" | "error" | "unknown";
/** Own descriptor presence only: no getters or traversal of error/result values. */
export function ownData(message: unknown, key: string): unknown {
  try {
    return typeof message === "object" && message !== null
      ? Object.getOwnPropertyDescriptor(message, key)?.value
      : undefined;
  } catch {
    return undefined;
  }
}
export function replyOutcome(message: unknown): Outcome {
  try {
    if (typeof message !== "object" || message === null) return "unknown";
    const error = !!Object.getOwnPropertyDescriptor(message, "error");
    const result = !!Object.getOwnPropertyDescriptor(message, "result");
    return error === result ? "unknown" : error ? "error" : "success";
  } catch {
    return "unknown";
  }
}
export const LIMITS = {
  workerEvents: 4096,
  mainEvents: 8192,
  mainCalls: 8192,
  instances: 64,
  errors: 64,
} as const;
