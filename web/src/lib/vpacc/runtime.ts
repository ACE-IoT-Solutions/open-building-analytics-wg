import type { Command, Reply, Snapshot, View } from "./protocol";
export class VpaccEngine {
  private worker = new Worker(
    new URL("../../workers/vpacc.worker.ts", import.meta.url),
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
  evaluate(ruleId: string, requestJson: string, viewIndex?: number) {
    return this.call({
      type: "evaluate",
      ruleId,
      requestJson,
      viewIndex,
    }) as Promise<Snapshot>;
  }
  fragments(
    ruleId: string,
    frameJson: string,
    bindingJson: string,
    paramsJson: string,
    viewIndex?: number,
  ) {
    return this.call({
      type: "fragments",
      ruleId,
      frameJson,
      bindingJson,
      paramsJson,
      viewIndex,
    }) as Promise<Snapshot>;
  }
  csv(
    ruleId: string,
    bytes: ArrayBuffer,
    bindingJson: string,
    paramsJson: string,
    viewIndex?: number,
  ) {
    return this.call(
      { type: "csv", ruleId, bytes, bindingJson, paramsJson, viewIndex },
      [bytes],
    ) as Promise<Snapshot>;
  }
  parameters(ruleId: string, paramsJson: string, viewIndex?: number) {
    return this.call({
      type: "parameters",
      ruleId,
      paramsJson,
      viewIndex,
    }) as Promise<Snapshot>;
  }
  window(token: string, start: number, count = 200) {
    return this.call({ type: "window", token, start, count }) as Promise<View>;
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
  invalidate() {
    return this.call({ type: "invalidate" });
  }
  private fail(error: Error) {
    for (const pending of this.pending.values()) pending.reject(error);
    this.pending.clear();
  }
  close() {
    this.worker.terminate();
    this.fail(new Error("VPACC worker closed"));
  }
}
