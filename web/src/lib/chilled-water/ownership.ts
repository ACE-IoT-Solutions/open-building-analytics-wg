import { onScopeDispose, watch } from "vue";

/** Synchronous card/availability changes and route disposal release the worker owner. */
export function bindChilledWaterOwnership(
  identity: () => unknown,
  available: () => boolean,
  release: () => void,
) {
  const stop = watch([identity, available], release, { flush: "sync" });
  onScopeDispose(() => {
    stop();
    release();
  });
}
