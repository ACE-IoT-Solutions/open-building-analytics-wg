/** Observe actual RPCs without replacing native functions or retaining old output graphs. */
export function installObserver() {
  const ActualWorker = window.Worker;
  const ledger = {
    calls: [] as {
      worker: number;
      id: number;
      type: string;
      requestJson?: string;
    }[],
    snapshots: [] as {
      worker: number;
      id: number;
      token: string;
      rowCount: number;
      segmentCount: number;
    }[],
    errors: [] as { worker: number; id: number; error: unknown }[],
    workers: 0,
  };
  Object.assign(window, { __szvavProfileLedger: ledger });
  window.Worker = class extends ActualWorker {
    private profileId = 0;
    constructor(url: string | URL, options?: WorkerOptions) {
      super(url, options);
      if (/unitarySZVAV\.worker/.test(String(url))) {
        this.profileId = ++ledger.workers;
        this.addEventListener("message", (event) => {
          if (event.data?.error)
            ledger.errors.push({
              worker: this.profileId,
              id: event.data.id,
              error: event.data.error,
            });
          const s = event.data?.result;
          if (s?.rowCount !== undefined)
            ledger.snapshots.push({
              worker: this.profileId,
              id: event.data.id,
              token: s.token,
              rowCount: s.rowCount,
              segmentCount: s.segmentCount,
            });
        });
      }
    }
    postMessage(message: unknown, transfer: Transferable[]): void;
    postMessage(message: unknown, options?: StructuredSerializeOptions): void;
    postMessage(
      message: unknown,
      options: Transferable[] | StructuredSerializeOptions = [],
    ) {
      if (this.profileId) {
        const data = message as {
          id: number;
          type: string;
          requestJson?: string;
        };
        ledger.calls.push({
          worker: this.profileId,
          id: data.id,
          type: data.type,
          ...(data.type === "evaluate"
            ? { requestJson: data.requestJson }
            : {}),
        });
      }
      if (Array.isArray(options)) super.postMessage(message, options);
      else super.postMessage(message, options);
    }
  };
}
