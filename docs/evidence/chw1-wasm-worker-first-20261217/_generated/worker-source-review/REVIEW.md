# CHW worker/runtime source review

Bounded SOURCE CLEAR for the pinned files/commit in receipt.json. No module import,
worker/WASM/browser/evaluator/test replay or Root source write occurred.

The worker awaits native readiness, releases previous ownership at boot/evaluate,
then validates profile and native rule availability before reading/copying the worker
request. It preserves original text/byte payloads and delegates all aggregate science
to native WASM. The store only retains, validates response shape and projects bounded
views; exact request/result exports remain available by the current session token.

Any worker RPC failure releases its store. Main runtime handles an error before the
pending-ID lookup, terminates the worker and rejects every outstanding promise, so a
stale/unknown delayed error cannot leave a newer token usable. Window/export invalid
requests also clear the newer store. Explicit close, synchronous ownership watches
and scope disposal release ownership. A failed engine requires a fresh instance.

The original structuredClone(Error) code-loss failure has a concrete source repair:
rpcFailure sends an explicit plain record with code/message/nativeJson rather than
a custom Error object. Complete native refusals remain in nativeJson; no native
outcome is fabricated. Legitimate native refusal snapshots are separate from RPC
transport failures and can retain their original refusal/request for export.

The boundary guard adds only the declared CHW native worker import allowance and
aggregate outcome field protections, with negative filename/component and fabrication
self-checks. It is explicitly a static architecture check, not a formal proof.
The reviewed modules perform no threshold/hold/confirmation/fault arithmetic.

This is transport-module source clearance. Future UI integration must keep its lazy
availability, input-edit release and new-engine recovery wiring explicit; the helper
alone does not claim those callsites or full keyboard/visual behavior. Saved actual66
worker success and upcoming corrected lifecycle checks remain author runtime evidence.
No browser/physical unavailable variant/performance claim is added here.
