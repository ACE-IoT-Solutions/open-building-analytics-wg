import {
  UUID,
  LIMITS,
  ownData,
  replyOutcome,
  type Outcome,
  type Capture,
  type Observer,
} from "./events";
export interface WorkerTarget {
  onmessage: ((...args: unknown[]) => unknown) | null;
  postMessage: (...args: unknown[]) => unknown;
  performance: { now(): number; mark(name: string): unknown };
}
/** Synchronous pre-module hook. Observer failures are retained, never native errors. */
export function installWorkerHooks(
  target: WorkerTarget,
  instanceId: string,
): Observer {
  if (!UUID.test(instanceId))
    throw Error("Diagnostic worker instance is not a UUID");
  let prototype: object | null = target;
  let descriptor: PropertyDescriptor | undefined;
  while (prototype && !descriptor) {
    descriptor = Object.getOwnPropertyDescriptor(prototype, "onmessage");
    prototype = Object.getPrototypeOf(prototype) as object | null;
  }
  if (!descriptor?.get || !descriptor.set)
    throw Error("No native onmessage descriptor");
  const read = descriptor.get,
    write = descriptor.set;
  let handler = read.call(target) as WorkerTarget["onmessage"];
  if (handler !== null)
    throw Error("Diagnostic prelude installed after native handler");
  const capture: Capture = { instanceId, events: [], errors: [], overflow: 0 };
  const record = (
    stage: string,
    id: unknown = null,
    command: unknown = null,
    outcome?: Outcome,
  ) => {
    try {
      if (capture.events.length >= LIMITS.workerEvents) {
        capture.overflow++;
        return;
      }
      const rpcId = typeof id === "number" ? id : null;
      const kind = typeof command === "string" ? command : null;
      const event = {
        sequence: capture.events.length + 1,
        instanceId,
        stage,
        rpcId,
        command: kind,
        now: target.performance.now(),
        outcome,
      };
      capture.events.push(event);
      target.performance.mark(
        `SZDIAG|worker|${instanceId}|${rpcId ?? 0}|${event.sequence}|${stage}`,
      );
    } catch (error) {
      if (capture.errors.length < LIMITS.errors)
        capture.errors.push(String(error));
      else capture.overflow++;
    }
  };
  let readinessObserved = false;
  const observer: Observer = {
    capture,
    rpc(id, type) {
      return {
        begin: (stage) => record(stage + ":begin", id, type),
        end: (stage) => record(stage + ":end", id, type),
        span(stage, call) {
          record(stage + ":begin", id, type);
          try {
            return call();
          } finally {
            record(stage + ":end", id, type);
          }
        },
      };
    },
    mark: (stage) => record(stage),
    load(call) {
      record("native-init-call:begin");
      // Return the ORIGINAL promise/value. Do not add settlement handlers, consume
      // thenables, suppress unhandled rejections, or introduce another await.
      try {
        return call();
      } finally {
        record("native-init-call:end");
      }
    },
    readyObserved() {
      if (!readinessObserved) {
        readinessObserved = true;
        record("native-ready-observed");
      }
    },
  };
  Object.defineProperty(target, "onmessage", {
    configurable: true,
    get: () => handler,
    set(next: WorkerTarget["onmessage"]) {
      handler = next;
      record(next === null ? "handler-cleared" : "handler-registered");
      write.call(
        target,
        next === null
          ? null
          : function (this: unknown, ...args: unknown[]) {
              const event = args[0] as {
                data?: { id?: unknown; type?: unknown };
              };
              record("handler-entry", event?.data?.id, event?.data?.type);
              return Reflect.apply(next, this, args);
            },
      );
    },
  });
  const post = target.postMessage;
  target.postMessage = function (this: unknown, ...args: unknown[]) {
    const message = args[0] as { id?: unknown };
    const id = ownData(message, "id"),
      outcome = replyOutcome(message);
    record("post-message:begin", id, null, outcome);
    try {
      return Reflect.apply(post, this, args);
    } finally {
      record("post-message:end", id, null, outcome);
    }
  };
  record("prelude-installed");
  return observer;
}
