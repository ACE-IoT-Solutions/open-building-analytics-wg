import { PROFILE_ID } from "./protocol";
import type { Command, Reply, Snapshot, Section, Page } from "./protocol";
export class UnitarySZVAVError extends Error {
  constructor(
    public code: string,
    public path: string,
    message?: string,
    public nativeJson?: string,
  ) {
    super(message ? `${code} at ${path}: ${message}` : `${code} at ${path}`);
  }
}
/** Worker-owned full native snapshots; only selected records cross into the live DOM. */
export class UnitarySZVAVEngine {
  private worker = new Worker(
    new URL("../../workers/unitarySZVAV.worker.ts", import.meta.url),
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
          new UnitarySZVAVError(
            data.error.code,
            data.error.path,
            data.error.message,
            data.error.nativeJson,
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
    return this.call({ type: "boot", profileId: PROFILE_ID, ruleId });
  }
  evaluate(ruleId: string, requestJson: string) {
    return this.call({
      type: "evaluate",
      profileId: PROFILE_ID,
      ruleId,
      requestJson,
    }) as Promise<Snapshot>;
  }
  read(token: string, section: Section, start: number) {
    return this.call({
      type: "window",
      token,
      section,
      start,
    }) as Promise<Page>;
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
    this.fail(new Error("SZVAV worker closed"));
  }
}
