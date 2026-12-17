import {
  PROFILE_ID,
  type Command,
  type Reply,
  type Snapshot,
  type Window,
} from "./protocol";

export class ChilledWaterError extends Error {
  constructor(
    public code: string,
    message: string,
    public nativeJson?: string,
  ) {
    super(`${code}: ${message}`);
  }
}
/** Owns one worker; a failed RPC releases its current result and every pending call. */
export class ChilledWaterEngine {
  private worker = new Worker(
    new URL("../../workers/chilledWater.worker.ts", import.meta.url),
    { type: "module" },
  );
  private next = 0;
  private closed = false;
  private pending = new Map<
    number,
    { resolve: (value: unknown) => void; reject: (error: Error) => void }
  >();
  constructor(private onInvalidated?: (error: Error) => void) {
    this.worker.onmessage = ({ data }: MessageEvent<Reply>) => {
      if (this.closed) return;
      if (data.error) {
        this.fail(
          new ChilledWaterError(
            data.error.code,
            data.error.message,
            data.error.nativeJson,
          ),
        );
        return;
      }
      const call = this.pending.get(data.id);
      if (!call) return;
      this.pending.delete(data.id);
      call.resolve(data.result);
    };
    this.worker.onerror = (event) => {
      if (!this.closed) this.fail(new Error(event.message));
    };
  }
  private call(command: Command): Promise<unknown> {
    if (this.closed)
      return Promise.reject(new Error("CHW aggregate worker closed"));
    const id = ++this.next;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      try {
        this.worker.postMessage({ ...command, id });
      } catch (error) {
        this.fail(error instanceof Error ? error : new Error(String(error)));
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
  window(token: string, start: number, count = 200) {
    return this.call({
      type: "window",
      token,
      start,
      count,
    }) as Promise<Window>;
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
    this.rejectPending(error);
    this.onInvalidated?.(error);
  }
  private rejectPending(error: Error) {
    for (const call of this.pending.values()) call.reject(error);
    this.pending.clear();
  }
  close() {
    this.closed = true;
    this.worker.terminate();
    this.rejectPending(new Error("CHW aggregate worker closed"));
  }
}
