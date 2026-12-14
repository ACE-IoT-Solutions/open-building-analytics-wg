# Complete OBA APAR policy draft for independent review

This clarifies the approved direction before schemas/cards or native code. The
first7338 checkpoint and continuation655b remain immutable. No numerical kernel
or expected-value evaluator has run. Future cards use additive schema0.4 with
`pipeline.apar`, leaving canonical0.2 and immutable Source0.3 behavior unchanged.

## Inputs, hardware and configuration

Each batch is one explicitly qualified hardware AHU. Binding includes a nonempty
stable `equipmentId` and topology `single-duct-hydronic-ahu`; every signal belongs
to that declared hardware/path. This is not inferred from a common name prefix.
Reserved `equipment_id` CSV labels are retained as exact strings, including
numeric-looking labels. If present, all must identify the same declared equipment
(or an explicit binding alias supplied by the caller). Mixed labels are a typed
input refusal before normalization. No implicit grouping or label-to-number cast.

Timestamp coordinates are finite UTC Unix seconds, strictly increasing. Duplicate,
nonfinite/out-of-order clocks or mismatched column lengths are typed errors with
original-row pointers. This family does not silently inherit Source0.3's PG
microsecond codec. The expected cadence is exactly60s. Any other adjacent interval
is a discontinuity: it supplies no held active/covered/fault time, resets every
sequence clock/bank/streak/counter, and the destination row starts a new sequence.
No interpolation or synthetic timer-boundary row is added.

Input shape and constant configuration errors reject the batch. Missing individual
current cells are tri-state row evidence, not shape errors. Typed Boolean/text/
NaN/Inf cells are missing; finite out-of-range occupancy/commands/endpoints are
invalid evidence. Explicit ASCII CSV numeric conversion belongs at transport.
Constant endpoint/range/tolerance errors reject configuration. Dynamic endpoint
errors make only the current context unknown, never an invented residual5.

For derived classification, canonical raw command percentages are0closed–100open.
Normalize heating/cooling first by100, and mixing by its separately bound current
minimum: `(DMP-minimum)/(100-minimum)`. No clamp. Minimum is finite0≤minimum<100.
All three mode tolerances are finite0≤epsilon<0.5. Both hydronic coils are required
by this topology. No absent-coil or feedback/command substitution is inferred.

Supplied modes require declared APAR provenance and allowed integers1–5. Mode5
means valid, fully observed current commands match no normal mode; missing/invalid
mode/context is null. G36 mode meanings/configurations never substitute. The
caller must bind APAR classifier tolerances consistently with the resolved family
configuration when deriving mode; the exact metadata proof is part of the pending
binding schema, not an excuse for hidden numeric defaults.

The occupied-operation status is controller occupied proof,0/1, not inferred
people presence. Fan-running status is not required by the occupancy-only source
core. A stricter fan gate would be a separate explicit future policy.

## Temporal and numerical order

1. Validate hardware/shape/configuration and clock. Detect/reset discontinuity.
2. Evaluate current occupancy. Known off resets all temporal state. Unknown/invalid
   occupancy resets occupancy, mode, banks, streaks and known-hour history.
3. On known occupied rows, start/preserve the occupancy clock immediately.
   Classify current mode, or validate the qualified supplied mode.
4. Unknown context preserves the valid occupancy clock, but resets mode clock,
   banks, per-rule streaks and known-hour transition history. It remains active/
   uncovered, not residual5. First returned known mode is a new baseline.
5. Known mode entry starts its clock and seeds every currently valid role bank.
   Every known mode change, including supported→supported and residual5, resets
   mode clock/banks/streaks and counts one real transition. It does not reset
   occupancy or continuous-known-hour history.
6. During occupied known-context warm-up and known unsupported modes, update valid
   role-local EWMAs. Normalize command operands before EWMA. Temperature and SAT
   target banks use their own current values. Weight is0<lambda≤1; recurrence is
   `lambda*current + (1-lambda)*previous`, seed=current after reset.
7. A missing predicate-only sensor clears only its bank and affected rule streak.
   Required-current-input policy forbids assessment from an old average. Other
   banks and valid occupancy/mode clocks continue. Return reseeds that role.
8. Rules1–27 assess only on applicable known modes, complete current inputs/banks,
   occupancy elapsed≥5400s and unchanged mode elapsed≥3600s. Both clocks start
   concurrently. True must persist≥3600s at an eligible observed row to confirm.
   False resets streak and is confirmed false; true pending is confirmed false;
   unassessed is confirmed null. No ordinary confirmation deadline is synthesized.
9. Rule28 requires occupancy elapsed≥5400s and a continuous known hour. It bypasses
   mode-delay and persistence. Count genuine known mode changes in `(t-3600,t]`;
   the first known mode is baseline. Unknown context/discontinuity breaks history.
   Early high counts remain diagnostic until that hour is complete.

All predicate inequalities are the table inequalities, including inclusive valve/
error boundaries. Rule18 completion and occupied5 are explicitly later-NIST
clarifications. Fraction separation below threshold or zero denominator gives
unknown input eligibility; it is not Boolean healthy. Fractions are unbounded and
unclamped. Minimum ventilation fraction is independent of mixing-command minimum.

Arithmetic uses declared finite binary64 operands and the displayed parenthesized
order. No undocumented epsilon changes a boundary. If an intermediate/filter/
comparison value is unrepresentable, the affected assessment is unknown with an
explicit arithmetic diagnostic, never an infinite true/false comparison. Preserve
unrelated valid banks and occupancy/mode clocks; clear the affected streak. A
failed filter bank must reseed from the next valid current sample. Exact overflow
bank behavior needs dedicated hand controls before numerical implementation.

## Duration/status precedence

Integrate only admitted60s original intervals. Last row holds no duration.
Occupied+supported context is active, including startup/delay/sensor-incomplete
periods. Occupied+unknown context is active/uncovered. Occupied+known unsupported
context is inactive for that rule. Unknown occupancy is zero active/uncovered.
Covered means raw/confirmed known; fault means confirmed true. There is no NIST-
prescribed coverage floor here, and no invented floor is applied.

Proposed summary precedence, to be reviewed against all hand traces:

1. Empty history: `not_assessed/no_data`.
2. No positive admitted interval: `not_assessed/no_active_time`, even if the lone
   final sample is fault/unsupported/unknown.
3. Positive fault duration: `fault`, reason null. Positive covered duration with
   no confirmed fault: `pass`, reason null. Partial coverage remains explicit;
   pass does not establish physically healthy equipment.
4. Positive active but zero covered: `not_assessed`, with strongest observed
   active-interval reason ordered `unrepresentable_arithmetic`, `unknown_context`,
   `missing_required_input`, `input_ineligible`, `occupancy_delay`, `mode_delay`,
   `transition_window_warmup`, then `no_coverage`.
5. Zero active with positive unknown-occupancy duration: `unknown_occupancy` before
   an unsupported/off claim. Otherwise positive known occupied/unsupported
   duration: `unsupported_operating_mode`; otherwise `unoccupied`.

Reasons describe observed held intervals, not whichever final point happens to
be last. A final zero-duration unknown does not erase a covered result. The
source documents do not prescribe this summary taxonomy; it is an OBA contract.
