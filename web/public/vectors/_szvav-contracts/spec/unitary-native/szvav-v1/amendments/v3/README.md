# SZ native arithmetic diagnostics v3

Root approved this original OBA native-v1 diagnostic resolution before full native
expected math. It supplements source freeze v2; old source packets, controls and
all historical expected bytes remain preserved. It does not claim G36 prescribes
IEEE754 edge behavior. The wire/diagnostic identities remain unchanged.

## Source facts and ordered numerical evaluation

The pinned C7 policy says nonfinite arithmetic makes its dependent branch unknown;
the literal registry supplies ordered expressions and exact readiness/operators.
FC06 thermal percentage is100*((current M-current R)/(current O-current R)).
Derived total flow is(current fan speed percent*design cooling flow)/current
MaxCoolSpeed percent. There is no squared fan-speed ratio. Do not reassociate,
rescale, rationalize, clamp fractions or replace exact-zero tests with epsilon.
Each admitted primitive is binary64; test its result before dependent evaluation.
Finite inputs whose subtraction, multiplication or division overflows do not
license comparison of infinity, inf/inf, or an algebraically repaired finite value.
Underflow to signed zero remains finite; subsequent readiness tests see that zero.

Shared guard is abs(mean R-mean O)>=6K, so exact6K satisfies the guard. The distance
comparison and percentage difference use strict greater-than. Current measurements
and branch-local readiness remain required. Tiny positive admitted MaxCoolSpeed is
not zero by policy; its arithmetic may nevertheless become unavailable. A static
zero MaxCoolSpeed fails binding admission, whereas an invalid current column value
is row evidence. No arithmetic diagnostic displaces earlier codec/clock admission.

## Closed original OBA diagnostic mapping

Finite-input nonfinite intermediate makes its dependent value unknown with
arithmetic_unavailable. This includes nonfinite shared-guard subtraction: infinity
does not satisfy eligibility. Exact-zero thermal denominator, nonpositive total,
and failed selected input-domain eligibility yield unknown/input_ineligible.
Existing wrong-kind/null measurement normalization remains missing evidence; this
mapping does not relabel missing measurements as finite-input arithmetic failure.
Both reason labels already exist in the closed SZ response vocabulary.

Dependencies and known strong three-valued results govern reason propagation.
Known final true/false keeps rawReason=null; an unavailable masked operand does not
poison a row or create an interval failure. Known-true OR may mask unknown branch;
false OR unknown remains unknown. Shared guard must be known true before the OR can
establish an assessment. Do not evaluate an unselected fraction method or unavailable
operand just to invent an error. Retain real separately exposed diagnostics where
the response contract provides them; do not fabricate branch trace fields.

## Existing mixed-cause precedence

The C7 contract and final suppression addendum already define summary priority.
After structural omission/empty input, positive public fault wins, then positive
coverage/floor. With neither, unresolved positive-duration interval reasons rank:
unknown_proof, unknown_context, unknown_reportability, arithmetic_unavailable,
missing_required_input, structural_branch_unavailable, input_ineligible, mode_delay,
measurement_warmup, transition_history_warmup. Only genuinely unresolved reportable
predicate intervals contribute lower predicate/arithmetic/window reasons; hidden
masked branch failure is not such an interval. Suppressed-only active context uses
operator_suppressed absent competing stronger unknown proof/context/reportability.
Original fallback no_coverage/state/off/no_active_time order remains unchanged.

This is a restatement of existing rank, not a new global-row failure policy.
No full native answer math is frozen here. Independent peer review precedes author
freeze; supplied-state interface remains a future gate without overall C7 closure.
