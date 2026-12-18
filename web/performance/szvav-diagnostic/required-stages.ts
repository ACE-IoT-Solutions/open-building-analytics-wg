import type { Capture } from "./events";
import type { Call } from "./prefix";
export interface ExpectedCall extends Call {
  outcome: "success" | "error";
}
const SUCCESS: Record<string, string[]> = {
  boot: [
    "ready-await",
    "release",
    "preflight",
    "json-parse",
    "post-message",
    "cleanup-local",
  ],
  evaluate: [
    "ready-await",
    "release",
    "preflight",
    "json-parse",
    "evaluate-owned",
    "snapshot-json",
    "json-parse",
    "post-message",
    "cleanup-local",
  ],
  clear: ["ready-await", "release", "post-message", "cleanup-local"],
  window: [
    "ready-await",
    "window-json",
    "json-parse",
    "post-message",
    "cleanup-local",
  ],
  export: ["ready-await", "export-json", "post-message", "cleanup-local"],
};
/** Outcomes come from the independent frozen driver plan, never inferred from replies. */
export function validateRequiredStages(
  capture: Capture,
  contracts: ExpectedCall[],
) {
  for (const call of contracts.filter(
    (c) => c.instanceId === capture.instanceId,
  )) {
    const events = capture.events.filter((e) => e.rpcId === call.id);
    const starts = events
      .filter((e) => e.stage.endsWith(":begin"))
      .map((e) => e.stage.slice(0, -6));
    const reply = events.filter((e) => e.stage === "post-message:end");
    if (reply.length !== 1 || reply[0].outcome !== call.outcome)
      throw Error(
        "Actual worker reply outcome differs from independent call contract",
      );
    for (const stage of ["ready-await", "cleanup-local"]) {
      if (starts.filter((name) => name === stage).length !== 1)
        throw Error("Missing whole universal required pair: " + stage);
    }
    if (call.outcome === "error") {
      // ANY RPC error releases current ownership. Earlier failure points may
      // legitimately omit preflight/evaluation/snapshot; never fabricate them.
      if (!starts.includes("release"))
        throw Error("Error reply omitted ownership release");
    } else {
      const required = SUCCESS[call.type];
      if (
        !required ||
        starts.length !== required.length ||
        starts.some((name, i) => name !== required[i])
      )
        throw Error(
          "Missing/extra/reordered whole required success stage pair",
        );
    }
    const readyEnd = events.find((e) => e.stage === "ready-await:end")!;
    const cleanup = events.find((e) => e.stage === "cleanup-local:begin")!;
    if (
      readyEnd.sequence >= reply[0].sequence ||
      cleanup.sequence <= reply[0].sequence
    )
      throw Error("Required await/reply/cleanup order differs");
  }
}
