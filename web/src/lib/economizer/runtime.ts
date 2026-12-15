import type { Command, Reply, Snapshot, Observation } from "./protocol";
export class EconomizerEngine {
  private worker = new Worker(
    new URL("../../workers/economizer.worker.ts", import.meta.url),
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
            new Error(
              `${data.error.code} at ${data.error.path}${data.error.sqlstate ? ` (SQLSTATE ${data.error.sqlstate})` : ""}: ${data.error.message || ""}`,
            ),
            data.error,
          ),
        );
      else pending.resolve(data.result);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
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
  evaluate(ruleId: string, requestJson: string) {
    return this.call({
      type: "evaluate",
      ruleId,
      requestJson,
    }) as Promise<Snapshot>;
  }
  csv(command: Extract<Command, { type: "csv" }>) {
    return this.call(command, [
      command.bytes,
      ...(command.weatherBytes ? [command.weatherBytes] : []),
    ]) as Promise<Snapshot>;
  }
  read(token: string, index: number) {
    return this.call({ type: "read", token, index }) as Promise<Observation>;
  }
  window(token: string, start: number, count = 200) {
    return this.call({ type: "window", token, start, count }) as Promise<
      Observation[]
    >;
  }
  parameters(ruleId: string, paramsJson: string, viewIndex?: number) {
    return this.call({
      type: "parameters",
      ruleId,
      paramsJson,
      viewIndex,
    }) as Promise<Snapshot>;
  }
  invalidate() {
    return this.call({ type: "invalidate" });
  }
  export(token: string) {
    return this.call({ type: "export", token }) as Promise<{
      resultJson: string;
      requestJson: string;
    }>;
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
    this.fail(new Error("Economizer worker closed"));
  }
}
