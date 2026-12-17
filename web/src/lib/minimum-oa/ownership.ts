import { onScopeDispose, watch } from "vue";

/** Component setup-scope lifetime, including in-place card/availability changes. */
export function bindMinimumOAOwnership(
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
