import { validateMainBounds } from "./main-bounds";
import { validateRequiredStages, type ExpectedCall } from "./required-stages";
import { UUID, type Event, type Capture } from "./events";
export interface Call {
  instanceId: string;
  id: number;
  type: string;
}
export interface Binding {
  instanceId: string;
  targetId: string;
  capture: Capture;
}
/** UUID comes from the constructor and actual target Runtime inspection, never URL/order guesses. */
export function validateCompletePrefix(calls: Call[], bindings: Binding[]) {
  const ids = new Set<string>(),
    targets = new Set<string>();
  for (const binding of bindings) {
    const { instanceId, targetId, capture } = binding;
    if (
      !UUID.test(instanceId) ||
      ids.has(instanceId) ||
      !targetId ||
      targets.has(targetId)
    )
      throw Error("Duplicate/invalid worker instance or actual target binding");
    ids.add(instanceId);
    targets.add(targetId);
    if (
      capture.instanceId !== instanceId ||
      capture.overflow ||
      capture.errors.length
    )
      throw Error("Incomplete/failed worker recorder");
    const events = capture.events;
    if (
      events.filter((e) => e.stage === "prelude-installed").length !== 1 ||
      events[0]?.stage !== "prelude-installed"
    )
      throw Error("Missing prelude prefix");
    if (events.filter((e) => e.stage === "handler-registered").length !== 1)
      throw Error("Unexpected handler registration lifecycle");
    for (const [index, event] of events.entries()) {
      if (
        event.instanceId !== instanceId ||
        event.sequence !== index + 1 ||
        !Number.isFinite(event.now) ||
        (index && event.now < events[index - 1].now)
      )
        throw Error("Worker event identity/order/clock differs");
    }
    const expected = calls.filter((c) => c.instanceId === instanceId);
    const observed = events.filter((e) => e.stage === "handler-entry");
    if (!expected.length || expected.length !== observed.length)
      throw Error("Missing RPC prefix");
    if (
      events.find((e) => e.stage === "handler-registered")!.sequence >=
      observed[0].sequence
    )
      throw Error("Late handler registration cannot establish a prefix");
    for (const [index, call] of expected.entries()) {
      if (
        !Number.isSafeInteger(call.id) ||
        call.id !== index + 1 ||
        observed[index].rpcId !== call.id ||
        observed[index].command !== call.type
      )
        throw Error("RPC prefix identity/order differs");
      const before = events.filter(
        (e) => e.stage === "post-message:begin" && e.rpcId === call.id,
      );
      const after = events.filter(
        (e) => e.stage === "post-message:end" && e.rpcId === call.id,
      );
      if (
        before.length !== 1 ||
        after.length !== 1 ||
        before[0].sequence <= observed[index].sequence ||
        after[0].sequence <= before[0].sequence
      )
        throw Error("Missing/duplicate/reordered RPC reply span");
    }
    if (
      events.some(
        (e) =>
          e.stage.startsWith("post-message:") &&
          !expected.some((c) => c.id === e.rpcId),
      )
    )
      throw Error("Unexpected reply identity");
  }
  if (calls.some((c) => !ids.has(c.instanceId)))
    throw Error("Unbound main-thread worker instance");
  return {
    workers: bindings.length,
    calls: calls.length,
    completePrefix: true as const,
  };
}

export function validateBoundCapture(
  main: {
    instances: string[];
    calls: Call[];
    events: Event[];
    errors: string[];
    overflow: number;
  },
  targets: Binding[],
  expectedWorkers: number,
  contracts: ExpectedCall[],
) {
  if (
    !Array.isArray(main.events) ||
    !Array.isArray(contracts) ||
    !Number.isSafeInteger(expectedWorkers) ||
    expectedWorkers < 1 ||
    main.errors.length ||
    main.overflow ||
    main.instances.length !== expectedWorkers ||
    new Set(main.instances).size !== expectedWorkers ||
    targets.length !== expectedWorkers ||
    targets.some((t) => !main.instances.includes(t.instanceId))
  )
    throw Error("Missing/extra/failed main-to-actual-target binding");
  if (
    contracts.length !== main.calls.length ||
    contracts.some(
      (c, i) =>
        c.instanceId !== main.calls[i].instanceId ||
        c.id !== main.calls[i].id ||
        c.type !== main.calls[i].type ||
        !["success", "error"].includes(c.outcome),
    )
  )
    throw Error("Missing/foreign independent call outcome contract");
  const result = validateCompletePrefix(main.calls, targets);
  validateMainBounds(main.events, contracts);
  for (const target of targets) {
    validateInstrumentedStages(target.capture);
    validateRequiredStages(target.capture, contracts);
  }
  return result;
}

/** Pair observed spans only; does not invent a Rust private-stage decomposition. */
export function validateInstrumentedStages(capture: Capture) {
  const events = capture.events;
  if (
    events.filter((e) => e.stage === "native-init-call:begin").length !== 1 ||
    events.filter((e) => e.stage === "native-init-call:end").length !== 1 ||
    events.filter((e) => e.stage === "native-ready-observed").length !== 1
  )
    throw Error("Missing cold-init/first-readiness observation");
  const initEnd = events.find((e) => e.stage === "native-init-call:end")!;
  const ready = events.find((e) => e.stage === "native-ready-observed")!;
  const registration = events.find((e) => e.stage === "handler-registered");
  const entry = events.find((e) => e.stage === "handler-entry");
  if (
    !registration ||
    !entry ||
    initEnd.sequence >= registration.sequence ||
    ready.sequence <= entry.sequence ||
    ready.sequence <= initEnd.sequence
  )
    throw Error("Cold-init/readiness order differs");
  const stacks = new Map<number | null, string[]>();
  for (const event of events) {
    const stack = stacks.get(event.rpcId) ?? [];
    if (event.stage.endsWith(":begin")) stack.push(event.stage.slice(0, -6));
    if (
      event.stage.endsWith(":end") &&
      stack.pop() !== event.stage.slice(0, -4)
    )
      throw Error("Incomplete or reordered diagnostic stage");
    stacks.set(event.rpcId, stack);
  }
  if ([...stacks.values()].some((stack) => stack.length))
    throw Error("Unclosed diagnostic stage");
}
