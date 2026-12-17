# VPACC procedural definitions, specification 0.4

`pipeline.vpacc` selects one of three channels under
`oba-vpacc-6964-corrected-60s-v1`. Python and Rust provide explicitly commissioned
batch APIs with the complete signed CUSUM diagnostics ABI. The cards remain draft;
SQL, R, Axon and CDL remain unimplemented. Generic streaming APIs refuse this family.
Existing canonical 0.2 and faithful Source 0.3 meanings are unchanged.

The [portable lexical transport](transport.md) defines Unicode preservation,
the container budget and cross-language text boundaries separately from typed admission.

Python callers use `evaluate_vpacc(id, frame, params, vpacc_binding=binding)` with
original-order UTC index and exact equipment labels. Rust callers use
`vpacc::evaluate`; the CLI `vpacc --rule ID --request JSON` and WASM `run_vpacc`
accept the explicit JSON request. Calibration is supplied by the caller; the APIs
infer neither hardware nor universal commissioning values. Native admission and
first independent replay evidence are preserved in
[the admission record](../../docs/evidence/vpacc-native-admission/README.md).

The governing family is NISTIR 6964 section 4. The initial cold-zone error explicitly
adopts the credited NISTIR 6994 equation 5c negative sign. Both primary reports include
target equality in the zero comfort band. The separate 6994 absolute-flow channel
and its ordinary alarm-reset behavior are not imported.

## Availability and commissioning

Each batch declares one exact hardware identifier and explicit channel structure.
The airflow channel requires pressure-independent tracking. A pressure-dependent
terminal omits that channel; an independently qualified zone channel remains usable.
The initial two-sided zone channel requires explicitly declared usable heating.
False omits it; omission is invalid configuration. Reheat requires an installed
coil and discharge sensor. No absent channel needs a fabricated point or numerical
calibration. Structural decisions precede numerical calibration and row readiness.

An available channel requires a commissioned signed mean, positive standard
deviation, nonnegative directional slack and positive directional limits. There are
no universal numerical calibration defaults. Hardware, channel, exact error
identity, SI quantity/unit, 60-second cadence and commissioning provenance must
match. Finite representation bounds are machine limits, not tuning recommendations.
Asymmetric directional values are an explicit OBA extension; common values retain
the previously specified S4 behavior.

The binding schema identifies already materialized canonical SI role columns.
External column/unit mapping is a separate explicit adapter responsibility; no
implicit aliases are admitted. Reheat air references need thermal-path provenance.
A serving-AHU approximation additionally identifies that AHU; proximity, a fan,
zone temperature or a water sensor cannot supply the reference. The stations are
not asserted exact coil ports, and their path belongs in commissioning.

## Current observations and time

Occupied truth is explicit. A binding declares Boolean or numeric-zero-one raw
encoding; there is no truthy-text, fan, command or schedule fallback. These hand
CSVs declare Boolean encoding and use the exact tokens `true` and `false`; empty
cells remain unknown. A case with explicit `typedInput` instead selects its typed JSON
frame; CSV quoting never supplies a cell type. The preserved CSV is a historical
projection when that discriminator is present. A future native CSV reader must honor that declared grammar,
while typed text remains missing evidence. This metadata admission does not
implement that reader or a runtime.

An explicitly supplied 60-second grid is anchored at the first observation.
Exact UTC microsecond coordinates admit fractional origins. The grid step is
60,000,000 microseconds, anchored at the first observation. Off-grid, duplicate and
backward clocks refuse before assessment. Missing grid
steps are gaps, contribute no held duration and reset occupied time and sums.
The first known occupied row starts a 3,600-second warm-up. Unoccupied or unknown
occupancy clears the clock and all sums. A channel-only missing or ineligible value
clears that channel's sums while known occupied time and other channels continue.

After warm-up, signed error is normalized by its commissioned distribution. Upper
and signed lower sums use the reviewed recurrence, compare strictly beyond their
limits, and do not reset merely because an alarm occurs. Raw equals confirmed.
A valid positive reheat command instead forces that channel's error and sums to
zero, with a known false comparison after warm-up; its missing temperature cells
are irrelevant on that branch. The score is not obtained by normalizing this
forced zero. Missing columns remain distinct from missing cells.

There is no G36 fan startup, operating-state gate, test mode, confirmation delay or
APAR temporal policy in this family. Native arithmetic and result diagnostics still require implementation review. The
metadata clock boundary uses exact microticks: extended ASCII calendar UTC tokens,
`.` or `,` fractions through six digits with optional extra zero tails, and `Z` or
`+00:00`. Nonzero submicrosecond digits refuse before parsing. Exact calendar
years 0001 through 9999 are supported without a host-timezone or pandas range.
Typed binary64 epoch seconds additionally require exact rational round-trip and
adjacent-microtick uniqueness; ISO calendar admission is broader.

## Symbolic presentation and hand fixtures

The existing `logic.kind: procedural` form records the reviewed steps.
`vpaccOperand` is a math-only reference to typed procedural locals and commissioning
metadata. It is never a numerical AST leaf, evaluator or substitute Boolean rule.
The read-only registry binds steps, symbols, dimensions, roles and error identities.

Separate case and expected schemas leave the old 0.2/0.3 schemas unchanged. Success
records retain hand raw/confirmed arrays, held summaries and signed accumulator
expectations. A refused clock records only policy identity and a typed error; it
does not manufacture a per-row alarm series or a zero assessment summary.
Configuration controls carry complete bindings and header inventories, including
invalid inputs, and compare semantic admission outcomes without evaluating a CUSUM.

The original 72 rule fixtures are deterministic projections of frozen literal/RLE hand
contracts. Relative hand times are materialized at 1970-01-01 UTC solely to make
valid ISO fixtures; they are not historical measurements. The original arrays,
held totals and source witnesses remain separately pinned. A separately frozen
73rd hand case distinguishes forced-zero reset from normalizing zero with a
nonzero commissioned mean. The original string-zero command case explicitly
selects a typed JSON input to preserve its authoritative string type. The evidence-only label
`missing_data` maps explicitly to the existing S5 kind `missing`.

Native selector refusal, installed/runtime conformance, arbitrary recalibration,
full C5 acceptance and a native interactive CUSUM lesson remain pending. The portal
only switches between two independently frozen hand presets.
