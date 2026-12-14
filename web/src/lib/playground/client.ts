export class Playground {
  private worker = new Worker(
    new URL("../../workers/playground.worker.ts", import.meta.url),
    { type: "module" },
  );
  private sequence = 0;
  private requests = new Map<
    number,
    { resolve: (v: unknown) => void; reject: (e: Error) => void }
  >();
  constructor() {
    this.worker.onmessage = ({ data }) => {
      const request = this.requests.get(data.requestId);
      if (!request) return;
      this.requests.delete(data.requestId);
      if (data.error) request.reject(new Error(data.error));
      else request.resolve(data.result);
    };
    this.worker.onerror = (event) => this.fail(new Error(event.message));
  }
  request<T>(
    type: string,
    payload: unknown = {},
    transfer: Transferable[] = [],
  ): Promise<T> {
    const requestId = ++this.sequence;
    return new Promise((resolve, reject) => {
      this.requests.set(requestId, { resolve: (v) => resolve(v as T), reject });
      this.worker.postMessage({ requestId, type, payload }, transfer);
    });
  }
  private fail(error: Error) {
    for (const item of this.requests.values()) item.reject(error);
    this.requests.clear();
  }
  close() {
    this.worker.terminate();
    this.fail(new Error("Playground closed."));
  }
}
export function download(parts: BlobPart[], filename: string, type: string) {
  const url = URL.createObjectURL(new Blob(parts, { type }));
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
