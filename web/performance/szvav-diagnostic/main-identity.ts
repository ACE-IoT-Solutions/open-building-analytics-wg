import {
  INSTANCE_PARAMETER,
  LIMITS,
  UUID,
  type Event,
  ownData,
  replyOutcome,
  type Outcome,
} from "./events";
import type { Call } from "./prefix";
/** Ordinary imported first-init module; no function-to-string closure assumptions. */
export function installMainIdentity(scope: typeof window) {
  const Original = scope.Worker;
  const calls: Call[] = [],
    instances: string[] = [],
    errors: string[] = [],
    events: Event[] = [];
  const phases: { instanceId: string; phase: string }[] = [];
  const state = {
    calls,
    instances,
    phases,
    phase: "unassigned",
    errors,
    events,
    overflow: 0,
  };
  const error = (value: unknown) => {
    if (errors.length < LIMITS.errors) errors.push(String(value));
    else state.overflow++;
  };
  const record = (
    instanceId: string,
    stage: string,
    rawId: unknown,
    outcome?: Outcome,
  ) => {
    try {
      if (events.length >= LIMITS.mainEvents) {
        state.overflow++;
        return;
      }
      const rpcId = typeof rawId === "number" ? rawId : null;
      const sequence = events.length + 1;
      events.push({
        instanceId,
        stage,
        rpcId,
        command: null,
        sequence,
        now: scope.performance.now(),
        outcome,
      });
      scope.performance.mark(
        `SZDIAG|main|${instanceId}|${rpcId ?? 0}|${sequence}|${stage}`,
      );
    } catch (value) {
      error(value);
    }
  };
  scope.Worker = class extends Original {
    private diagnosticInstance: string | null = null;
    constructor(script: string | URL, options?: WorkerOptions) {
      const url = new URL(String(script), scope.location.href);
      const selected = /unitarySZVAV\.worker/.test(url.pathname);
      let id: string | null = null;
      if (selected) {
        if (url.searchParams.has(INSTANCE_PARAMETER))
          throw Error("Worker URL already has a diagnostic instance");
        id = scope.crypto.randomUUID();
        if (!UUID.test(id) || instances.includes(id))
          throw Error("Invalid/duplicate instance UUID");
        url.searchParams.set(INSTANCE_PARAMETER, id);
      }
      super(selected ? url : script, options);
      this.diagnosticInstance = id;
      if (id) {
        if (instances.length < LIMITS.instances) {
          instances.push(id);
          phases.push({ instanceId: id, phase: state.phase });
        } else state.overflow++;
        const instance = id;
        this.addEventListener("message", (event) =>
          record(
            instance,
            "receive-before-client",
            ownData(event.data, "id"),
            replyOutcome(event.data),
          ),
        );
      }
    }
    postMessage(
      ...forwarded: [
        message: unknown,
        options?: StructuredSerializeOptions | Transferable[],
      ]
    ) {
      const message = forwarded[0];
      const instance = this.diagnosticInstance;
      let rpcId: unknown;
      let command: unknown;
      if (instance) {
        try {
          // Observe only own data descriptors. Never invoke getters just to log.
          const data =
            typeof message === "object" && message !== null ? message : {};
          rpcId = Object.getOwnPropertyDescriptor(data, "id")?.value;
          command = Object.getOwnPropertyDescriptor(data, "type")?.value;
          if (calls.length >= LIMITS.mainCalls) state.overflow++;
          else
            calls.push({
              instanceId: instance,
              id: rpcId as number,
              type: command as string,
            });
        } catch (value) {
          error(value);
        }
        record(instance, "post-before", rpcId);
      }
      try {
        return Reflect.apply(Original.prototype.postMessage, this, forwarded);
      } finally {
        if (instance) record(instance, "post-after", rpcId);
      }
    }
  };
  return state;
}
