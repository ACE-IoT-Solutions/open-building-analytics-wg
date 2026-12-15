import type {
  AircxCollection,
  AircxReply,
  AircxCommand,
  AircxSnapshot,
} from "./protocol";
export class AircxError extends Error {
  constructor(
    public code: string,
    public path: string,
    message?: string,
  ) {
    super(message ? `${code} at ${path}: ${message}` : `${code} at ${path}`);
  }
}
/** Worker-owned full native snapshots; only selected records cross into the live DOM. */
export class AircxEngine {
  private worker = new Worker(
    new URL("../../workers/aircx.worker.ts", import.meta.url),
    { type: "module" },
  );
  private next = 0;
  private pending = new Map<
    number,
    { resolve: (value: unknown) => void; reject: (error: Error) => void }
  >();
  constructor() {
    this.worker.onmessage = ({ data }: MessageEvent<AircxReply>) => {
      const request = this.pending.get(data.id);
      if (!request) return;
      this.pending.delete(data.id);
      if (data.error)
        request.reject(
          new AircxError(data.error.code, data.error.path, data.error.message),
        );
      else request.resolve(data.result);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
  }
  private call(
    request: AircxCommand,
    transfer: Transferable[] = [],
  ): Promise<unknown> {
    const id = ++this.next;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.worker.postMessage({ ...request, id }, transfer);
    });
  }
  boot(conditionId: string) {
    return this.call({ type: "boot", conditionId });
  }
  evaluate(conditionId: string, requestJson: string) {
    return this.call({
      type: "evaluate",
      conditionId,
      requestJson,
    }) as Promise<AircxSnapshot>;
  }
  evaluateCsv(
    conditionId: string,
    bytes: ArrayBuffer,
    clockColumn: string,
    clockKind: "utc" | "micros",
    bindingJson: string,
    parametersJson: string,
  ) {
    return this.call(
      {
        type: "evaluate-csv",
        conditionId,
        bytes,
        clockColumn,
        clockKind,
        bindingJson,
        parametersJson,
      },
      [bytes],
    ) as Promise<AircxSnapshot>;
  }
  read(token: string, collection: AircxCollection, index: number) {
    return this.call({ type: "read", token, collection, index });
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
    this.fail(new Error("C6 worker closed"));
  }
}
