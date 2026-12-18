/** Imported FIRST by the diagnostic-only transform, before worker handler setup. */
import { INSTANCE_PARAMETER, ownData } from "./events";
import { installWorkerHooks, type WorkerTarget } from "./worker-hooks";
const tokenAtPrelude = ownData(globalThis, "__obaSzvavProfilerReady");
const query = new URL(globalThis.location.href).searchParams.getAll(
  INSTANCE_PARAMETER,
);
if (query.length !== 1)
  throw Error("Diagnostic worker needs one explicit instance binding");
export const observer = installWorkerHooks(
  globalThis as unknown as WorkerTarget,
  query[0],
);
Object.assign(observer.capture, {
  profilerTokenAtPrelude:
    typeof tokenAtPrelude === "string" ? tokenAtPrelude : null,
});
Object.defineProperty(globalThis, "__obaSzvavDiagnostic", {
  value: observer.capture,
  configurable: false,
});
