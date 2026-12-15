# C7 operational review addendum

This separately pinned Root-approved clarification supersedes only the ambiguous
wording identified below. The original7efba735/131-case checkpoint stays byte-exact.
No source equation, numeric expectation, role registry, card, schema or kernel changes.

## Explicit fan-flow domains

Current fan-speed command has finite numerical0..100 percent domain, inclusive.
MaxCoolSpeed has finite numerical(0,100] percent domain. Both use the same declared
percent scale. Typed Boolean/text/null is not a numerical command. Static constants
outside their declared domain reject configuration; invalid current column values
make only the selected derived-flow fraction branch unknown/input_ineligible.
The shared thermal separation guard and distance branch retain their independent
readiness. A known-true distance branch can still fault with a known-true guard;
otherwise unknown fraction prevents a healthy verdict. Proof is the explicit
operation status, never reconstructed from fan speed. Fan speed zero does not
change proof; it makes derived zero-total flow ineligible. Speed above MaxCoolSpeed
but within0..100 is not clipped or automatically rejected; the displayed flow
expression still applies, provided all other inputs are valid.

## Selected method and current MAT

Unselected thermal fraction adds no EXTRA current-only role/binding requirements.
It does not remove R/O/M measurement-bank source columns required by shared guard
or distance evaluation. The old abstract binding case named
thermalCurrentColumnsAbsent means only absence of any additional bindings belonging
exclusively to the inactive fraction method, not absence of all raw R/O/M columns.

Current required evidence is branch-local: shared averaged R/O separation additionally
needs current finite R/O; the distance branch additionally needs current finite MAT
and its processed mean. Thus current MAT null blocks distance even if the past MAT
mean is numeric. Station fraction does not require current MAT. With a known-true
shared guard, station true plus unknown distance faults; station false plus unknown
distance is unknown. This is not a blanket current-MAT gate over the entire OR.
Thermal fraction retains its current R/M/O requirements and exact nonzero denominator.

Structural MAT absence under station selection is distinct from a present-column
row hole and retains structural_branch_unavailable provenance for the distance
branch. Neither can be relabeled healthy, silently dropped, or filled from SAT.

## Suppression precedence and actual hidden failures

Known proof/applicable context with known suppression1 remains active. If all such
active duration is deliberately suppressed and no positive public coverage/fault
or unknown proof/context/reportability competes, select not_assessed/
operator_suppressed even when actual hidden raw is missing, arithmetic-unknown or
warming up. Preserve actual raw, failure diagnostics and unsuppressed confirmation;
never invent a hidden healthy or fault result. This explicitly supersedes any
reading of contract summary step4 that promoted those hidden predicate reasons.

Unknown proof, unknown applicability/context and unknown reportability still have
priority. In mixed known-suppressed and reportable intervals, lower missing/arithmetic/
warmup reasons are selected only from the reportable unresolved intervals. Positive
public fault wins; positive covered time follows the already frozen coverage rule.
A suppressed raw hole still clears its real confirmation streak, so release does
not restore a fictional continuous-true alarm. Operator suppression controls alarm
reporting, not numerical evidence or the bank/clock fold.

## Units

The absolute temperature examples in README/banks are canonical degrees Celsius,
matching the existing role registry. Temperature differences/allowances are K.
Earlier wording calling those absolute examples canonical K is corrected here;
no literal value or affine mean/difference expectation changes. No role definition
or conversion logic is introduced by this editorial correction.
