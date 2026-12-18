import type { Event } from "./events";
import type { ExpectedCall } from "./required-stages";
/** Complete posted/received bounds; receiver markers do not isolate pure queue time. */
export function validateMainBounds(events: Event[], contracts: ExpectedCall[]) {
  for (const [index, event] of events.entries()) {
    if (
      event.sequence !== index + 1 ||
      !Number.isFinite(event.now) ||
      (index && event.now < events[index - 1].now) ||
      !contracts.some(
        (c) => c.instanceId === event.instanceId && c.id === event.rpcId,
      )
    )
      throw Error("Unknown/reordered main bound event");
    if (
      !["post-before", "post-after", "receive-before-client"].includes(
        event.stage,
      )
    )
      throw Error("Unexpected main bound stage");
  }
  for (const call of contracts) {
    const own = events.filter(
      (e) => e.instanceId === call.instanceId && e.rpcId === call.id,
    );
    const before = own.filter((e) => e.stage === "post-before");
    const after = own.filter((e) => e.stage === "post-after");
    const receive = own.filter((e) => e.stage === "receive-before-client");
    if (
      own.length !== 3 ||
      before.length !== 1 ||
      after.length !== 1 ||
      receive.length !== 1 ||
      before[0].sequence >= after[0].sequence ||
      after[0].sequence >= receive[0].sequence
    )
      throw Error("Missing/duplicate/reordered whole main RPC bound");
    if (receive[0].outcome !== call.outcome)
      throw Error(
        "Actual main reply outcome differs from independent call contract",
      );
  }
}
