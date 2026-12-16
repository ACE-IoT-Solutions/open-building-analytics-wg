import type { Command, Reply, Snapshot, Page, Section } from "./protocol";
export class ResetTrimEngine {
  private worker = new Worker(
    new URL("../../workers/resetTrim.worker.ts", import.meta.url),
    { type: "module" },
  );
  private sequence = 0;
  private pending = new Map<
    number,
    { resolve: (value: unknown) => void; reject: (reason: Error) => void }
  >();
  constructor() {
    this.worker.onmessage = ({ data }: MessageEvent<Reply>) => {
      const pending = this.pending.get(data.id);
      if (!pending) return;
      this.pending.delete(data.id);
      if (data.error)
        pending.reject(
          Object.assign(
            new Error(`${data.error.code} at ${data.error.path}`),
            data.error,
          ),
        );
      else pending.resolve(data.result);
    };
    this.worker.onerror = (event) => {
      this.fail(new Error(event.message));
    };
  }
  call(command: Command, transfer: Transferable[] = []): Promise<unknown> {
    const id = ++this.sequence;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.worker.postMessage({ ...command, id }, transfer);
    });
  }
  boot(ruleId: string) {
    return this.call({ type: "boot", ruleId });
  }
  evaluate(ruleId: string, requestJson: string, index?: number) {
    return this.call({
      type: "evaluate",
      ruleId,
      requestJson,
      index,
    }) as Promise<Snapshot>;
  }
  window(token: string, section: Section, start: number, count = 200) {
    return this.call({
      type: "window",
      token,
      section,
      start,
      count,
    }) as Promise<Page>;
  }
  export(token: string) {
    return this.call({ type: "export", token }) as Promise<{
      resultJson: string;
    }>;
  }
  invalidate() {
    return this.call({ type: "invalidate" });
  }
  clear() {
    return this.call({ type: "clear" });
  }
  private fail(error: Error) {
    for (const pending of this.pending.values()) pending.reject(error);
    this.pending.clear();
  }
  close() {
    this.worker.terminate();
    this.fail(new Error("RESET/TRIM worker closed"));
  }
}
