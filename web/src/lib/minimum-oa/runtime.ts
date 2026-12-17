import {
  PROFILE_ID,
  type Command,
  type Reply,
  type Snapshot,
} from "./protocol";
export class MinimumOAError extends Error {
  constructor(
    public code: string,
    message: string,
    public nativeJson?: string,
  ) {
    super(`${code}: ${message}`);
  }
}
/** Full aggregate envelopes only; no JS scientific calculations or row projection. */
export class MinimumOAEngine {
  private worker = new Worker(
    new URL("../../workers/minimumOA.worker.ts", import.meta.url),
    { type: "module" },
  );
  private next = 0;
  private closed = false;
  private pending = new Map<
    number,
    { resolve: (value: unknown) => void; reject: (error: Error) => void }
  >();
  constructor() {
    this.worker.onmessage = ({ data }: MessageEvent<Reply>) => {
      const call = this.pending.get(data.id);
      if (!call) return;
      this.pending.delete(data.id);
      if (data.error)
        call.reject(
          new MinimumOAError(
            data.error.code,
            data.error.message,
            data.error.nativeJson,
          ),
        );
      else call.resolve(data.result);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
  }
  private call(command: Command): Promise<unknown> {
    if (this.closed)
      return Promise.reject(new Error("OA aggregate worker closed"));
    const id = ++this.next;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      try {
        this.worker.postMessage({ ...command, id });
      } catch (error) {
        this.pending.delete(id);
        reject(error);
      }
    });
  }
  boot(ruleId: string) {
    return this.call({ type: "boot", ruleId, profileId: PROFILE_ID });
  }
  evaluate(ruleId: string, request: string | Uint8Array) {
    return this.call({
      type: "evaluate",
      ruleId,
      profileId: PROFILE_ID,
      request,
    }) as Promise<Snapshot>;
  }
  export(token: string) {
    return this.call({ type: "export", token }) as Promise<{
      request: string | Uint8Array;
      resultJson: string;
    }>;
  }
  clear() {
    return this.call({ type: "clear" });
  }
  private fail(error: Error) {
    this.closed = true;
    this.worker.terminate();
    for (const call of this.pending.values()) call.reject(error);
    this.pending.clear();
  }
  close() {
    this.worker.terminate();
    this.fail(new Error("OA aggregate worker closed"));
  }
}
