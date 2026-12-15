# W3 economizer interaction overlay

This overlay follows the frozen browser checkpoint
`aae5dc8ccb327bb0f7da5e80b3513da25475d1ff`. Its original evidence is retained
byte-for-byte. It also inherits metadata integration
`5db2d08cf47ec8aae821d14e7eccc6ddfa908c8e` (local `74ef097f`), including the
literal weather sidecar projection. The trusted registry remains
`aa880c43bdd59515f17a74f26b1c701932d058fd52cc9eb38392e51088d738ae`.

W3 now provides actual worked-example loading, continuous parameter controls,
a bounded input trend and a keyboard-operable observation scrubber. The loader
copies literal input/weather cell strings into local CSV files and supplies the
case's explicit binding/parameters to the actual native worker. It never reads
expected outputs. Empty projected weather sidecars remain zero-row sidecars.
Examples whose parameters/bindings are edited are labelled as edited examples.

Parameter controls use existing card units, defaults and bounds with `step=any`.
They preserve every untouched raw JSON numeric token; only the edited value is
replaced. The raw JSON editor remains available. Input changes invalidate old
snapshots/exports immediately. Parameter edits coalesce within a microtask and
retain only the latest pending input while evaluation is active. Every evaluation,
including repeated identical parameters, calls the native batch again. Input
retention is not a result cache. A failed replacement drops prior retained input.

The observation-index view shows at most 200 consecutive original rows. Its
horizontal axis spaces observations evenly and makes no duration claim. The
scrubber exposes the original clock, admitted caller input values and native raw/
confirmed Booleans. Missing cells break lines. Pure display scaling normalizes
extreme finite values without narrowing exact evaluation or producing NaN SVG
geometry. The native exact-duration summary remains separate. This API does not
return effective weather operands; the browser does not reconstruct native
weather MAX/as-of association. Plotted columns may be unmapped, and the explicit
native role binding alone determines operands.

The worker retains original inputs and complete native output, returning only
bounded row windows to the DOM. Native export still emits the unchanged original
five-field JSON string: profileId, raw, confirmed, summary and sourceSummary.
There is no sourceExecution field, invented timeline, trailing hold or browser
fault/confirmation calculation. These are educational reference screens, not
commissioned controls or healthy-equipment certificates.

## Evidence

Actual private native proof uses Rust freeze
`0346759e4a6e124105a6956e33794c8dcb2462f6`, artifact `presented-positive-web`,
WASM SHA256 `d5c85f67fde4e5aa5fd9a409b8fc8d2322180adb4f1fa7a6ae7af31f44a871a5`.
Source capabilities remain unavailable; this is not native capability admission.
The ignored local WASM assets were restored afterward to the normal all-unavailable
`presented-nim-web` artifact; availability/priority/math-page smoke checks passed.
The frozen 355 JSONL request/expectation bytes are copied verbatim under
`_generated/frozen-corpus` for checkout-portable proof tests; their original SHA256
pins are unchanged.

The functional suite checks the frozen 355 native cases without changing any
expectation, all six actual examples and sidecars, native outcome changes,
continuous controls, indexed point equality, broad calendar clocks, missing-line
breaks, extreme finite values, stale-input release, coalescing without a result
cache, privacy, mobile/keyboard/axe and all 104 prior teaching pages.

Performance cohorts use complete 2,000-row native evaluations, not three-row
examples. Budgets remain 5 ms warm worker p95 (five warmups, 25 samples), 16.7 ms
complete parameter-to-chart DOM p95 (20 samples), and 60 seconds for complete
100,000-row CSV evaluation with interface response below 250 ms. The chart is
explicitly a bounded 200-row window over that full native result. Each first
result/failure is retained separately; final measurements are recorded in the
manifest. Final true-2k worker maximum p95 was 1.7 ms; UI p95 was
5.2 ms constant / 4.9 ms alternating. The final 100k CSV run took 425 ms,
with fewer than 1000 DOM nodes, response below 250 ms and zero outbound requests.
Original frozen PNGs and the prior aae checkpoint are not rewritten.

Generated logs/receipts under `_generated` retain original machine output and
are exempt from authored-source length checks. Module responsibilities are split
below 500 lines. Existing build chunk-size warnings are reported in the logs.
W3 interaction is complete within the explicit observation-index/effective-weather
limits above. Only the quiz remains deferred; native capability admission is a
separate review gate. No merge, push or publication is part of this overlay.
