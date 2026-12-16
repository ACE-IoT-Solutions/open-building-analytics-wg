import type { Command, Reply, Snapshot } from "./protocol";
export class ScheduleRuntimeError extends Error {
  constructor(
    public code: string,
    public path: string,
    message?: string,
  ) {
    super(message ? `${code} at ${path}: ${message}` : `${code} at ${path}`);
  }
}
/** Worker-owned full native snapshots; only selected records cross into the live DOM. */
export class ScheduleRuntimeEngine {
  private worker = new Worker(
    new URL("../../workers/scheduleRuntime.worker.ts", import.meta.url),
    { type: "module" },
  );
  private next = 0;
  private pending = new Map<
    number,
    { resolve: (value: unknown) => void; reject: (error: Error) => void }
  >();
  constructor() {
    this.worker.onmessage = ({ data }: MessageEvent<Reply>) => {
      const request = this.pending.get(data.id);
      if (!request) return;
      this.pending.delete(data.id);
      if (data.error)
        request.reject(
          new ScheduleRuntimeError(
            data.error.kind,
            data.error.path,
            data.error.message,
          ),
        );
      else request.resolve(data.result);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
  }
  private call(
    request: Command,
    transfer: Transferable[] = [],
  ): Promise<unknown> {
    const id = ++this.next;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.worker.postMessage({ ...request, id }, transfer);
    });
  }
  boot(ruleId: string) {
    return this.call({ type: "boot", ruleId });
  }
  evaluate(ruleId: string, requestJson: string) {
    return this.call({
      type: "evaluate",
      ruleId,
      requestJson,
    }) as Promise<Snapshot>;
  }
  read(token: string, offset: number) {
    return this.call({ type: "read", token, offset }) as Promise<
      Record<string, unknown[]>
    >;
  }
  export(token: string) {
    return this.call({ type: "export", token }) as Promise<{
      requestJson: string;
      resultJson: string;
    }>;
  }
  clear() {
    return this.call({ type: "clear" });
  }
  private fail(error: Error) {
    for (const request of this.pending.values()) request.reject(error);
    this.pending.clear();
  }
  close() {
    this.worker.terminate();
    this.fail(new Error("Schedule/runtime worker closed"));
  }
}
