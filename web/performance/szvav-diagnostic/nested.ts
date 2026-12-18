/** Non-flattened worker CDP session, retaining protocol errors rather than falling back. */
import type { CDPSession } from "@playwright/test";
export class NestedSession {
  private sequence = 0;
  private pending = new Map<
    number,
    {
      resolve: (value: unknown) => void;
      reject: (error: Error) => void;
      timer: ReturnType<typeof setTimeout>;
    }
  >();
  private listeners = new Map<
    string,
    ((value: Record<string, unknown>) => void)[]
  >();
  constructor(
    private parent: CDPSession,
    readonly id: string,
  ) {}
  receive(message: string) {
    const data = JSON.parse(message) as {
      id?: number;
      result?: unknown;
      error?: unknown;
      method?: string;
      params?: Record<string, unknown>;
    };
    if (data.id !== undefined) {
      const request = this.pending.get(data.id);
      if (!request) return;
      this.pending.delete(data.id);
      clearTimeout(request.timer);
      if (data.error) request.reject(Error(JSON.stringify(data.error)));
      else request.resolve(data.result);
    } else if (data.method) {
      for (const listener of this.listeners.get(data.method) ?? [])
        listener(data.params ?? {});
    }
  }
  on(method: string, listener: (value: Record<string, unknown>) => void) {
    this.listeners.set(method, [
      ...(this.listeners.get(method) ?? []),
      listener,
    ]);
  }
  send<T = Record<string, unknown>>(method: string, params = {}): Promise<T> {
    const id = ++this.sequence;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(Error(`CDP timeout: ${method}`));
      }, 10000);
      this.pending.set(id, {
        resolve: (value) => resolve(value as T),
        reject,
        timer,
      });
      void this.parent
        .send("Target.sendMessageToTarget", {
          sessionId: this.id,
          message: JSON.stringify({ id, method, params }),
        })
        .catch((error) => {
          clearTimeout(timer);
          this.pending.delete(id);
          reject(error);
        });
    });
  }
  detached() {
    for (const request of this.pending.values()) {
      clearTimeout(request.timer);
      request.reject(Error("Worker CDP detached"));
    }
    this.pending.clear();
  }
}
