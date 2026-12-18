/** Diagnostic transport setup only; wall mode has no debugger/token startup hooks. */
import type { RealmSession } from "./script-realm";
export async function startWorkerSampling(
  session: RealmSession,
  realm: { armAndResume: (started: boolean) => Promise<void> } | undefined,
  acknowledged: () => void,
) {
  await session.send("Runtime.enable");
  if (realm) {
    await session.send("Debugger.enable");
    await session.send("Debugger.setPauseOnExceptions", { state: "none" });
  }
  await session.send("Profiler.enable");
  await session.send("Profiler.setSamplingInterval", { interval: 1000 });
  await session.send("Profiler.start");
  acknowledged();
  if (realm) await realm.armAndResume(true);
  else await session.send("Runtime.runIfWaitingForDebugger");
}
