/** Inspector-only metadata reads; stopping cannot precede the final cleanup proof. */
interface Metadata {
  events: { rpcId: number | null; stage: string }[];
}
export async function awaitCleanupThenStop<T extends Metadata>(
  read: () => Promise<T | undefined>,
  pause: () => Promise<void>,
  stop: (quiescenceReached: boolean) => Promise<void>,
  attempts = 20,
): Promise<T> {
  let reached = false;
  try {
    for (let attempt = 0; attempt < attempts; attempt++) {
      const metadata = await read();
      const entries =
        metadata?.events.filter((e) => e.stage === "handler-entry") ?? [];
      if (
        metadata &&
        entries.length &&
        entries.every((entry) =>
          metadata.events.some(
            (end) =>
              end.rpcId === entry.rpcId && end.stage === "cleanup-local:end",
          ),
        )
      ) {
        reached = true;
        return metadata;
      }
      if (attempt + 1 < attempts) await pause();
    }
    throw Error(
      "HOLD: final handler cleanup not proven within bounded metadata polls",
    );
  } finally {
    // Even a failed capture retains its raw CPU profile, explicitly uncredited.
    await stop(reached);
  }
}
