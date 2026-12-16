# FCU pre-native vocabulary amendment v3

This additive clarification closes diagnostic spellings and projections left open
by v1/v2. Transport ID and science policy do not change. Existing packets,76hand
transport controls,470condition controls and155operational witnesses remain exact.
No candidate outputs or detector answers informed this amendment. Native author
handoff/freezing awaits independent review of the new packet.

Use v3 response/trace/segment schemas and vocabulary definitions in place of their
v1 counterparts; v1 request and v2 geometry/history rules remain. This amendment
supersedes only ambiguous strings, structural no-fold projection and collision
pointer. Its manifest supersedes earlier handoff allowlists; old manifests remain
provenance. Scientific truth, durations, resets and reason precedence do not change.

## State diagnostic

Known derived state1..4 has reason=null. Unknown state has missing_command when the
first bad installed command is null, otherwise invalid_command for a nonnull wrong
kind, nonfinite or out-of-domain command. Scan installed heating then cooling;
absent coils are structurally inactive, not fabricated bad commands. Derive command
state independently of proof, mode/test and operator suppression. State-history
resets are separate from this instantaneous diagnostic. Structural omission uses
state=null/reason=structural_unavailable instead of evaluating commands.

missing_command/invalid_command are NEW original projection labels for the already
reviewed missing/invalid distinction. They are not new detector states or source
clauses. structural_unavailable reuses the existing structural omission tag.

## Independent mean diagnostic

A ready bank has finite value, ready=true, reason=null. A nonready bank has
value=null, ready=false and exactly one reason. Priority is structural_unavailable;
proof_off; unknown_proof; current_missing; gap; measurement_warmup;
arithmetic_unavailable. Here current_missing covers null/wrong-kind/nonfinite
current measurements. gap applies only when the current observation is the actual
destination of an excluded grid gap AND a positive window is incomplete. Other
incomplete windows use measurement_warmup. With known proof/current and W0, the
bank is immediately ready even at a gap destination. Arithmetic reason requires
otherwise available coverage/current evidence and an unavailable numerical mean.
Unknown/unsupported diagnostic state, mode/test and suppression do not override a
valid independent bank. Later observations after a hole or gap use ordinary
measurement_warmup while their window remains incomplete.

proof_off/current_missing/gap are original v1 projection spellings. Other tags
reuse reviewed science vocabulary. This table resolves only which diagnostic to
report for simultaneous failures; it cannot repair missingness or alter bank math.

## Raw and segment diagnostics

rawReason is null exactly when instantaneous raw is known (true OR false).
Otherwise select the first applicable fact in this order: structural_unavailable;
unknown_proof; equipment_off; unknown_context; operating_state_not_applicable;
arithmetic_unavailable; missing_required_input; mode_delay; measurement_warmup;
transition_history_warmup. Known proof off is equipment_off here, distinct from
bank projection proof_off. Unknown context includes unknown diagnostic state or
missing/future original served-group mode evidence. Test cannot repair missing
mode evidence. Missing required current target/measurement is missing_required_input;
valid current but incomplete bank is measurement_warmup. Unsupported state does
not become missing input. Counter readiness uses transition_history_warmup.

For concurrent unresolved predicate/mode/window facts, use the reviewed unresolved
reason rank, not incidental implementation short circuit. Gather only genuine
facts established by their declared readiness; do not execute unavailable operands
to invent arithmetic failure. Suppression/reportability and ordinary alarm-delay
waiting do not change rawReason. Known raw awaiting confirmation has no invented
confirmation_wait tag. Mode delay is bypassed only by actual bounded test state;
test never bypasses proof, context, inputs, history or operator reportability.

Each segment reason describes unresolved public assessment: first unknown_proof,
equipment_off, unknown_context or operating_state_not_applicable when applicable;
then unknown_reportability; then known operator suppression gives operator_suppressed;
otherwise use actual rawReason. Thus hidden raw/bank diagnostics survive suppression
separately, while the public segment reason does not falsely promote hidden failures.
Known raw with known-unsuppressed reporting has segment reason=null, including
ordinary confirmation waiting. Raw known false and true use the same null convention.

## Summary vocabulary and status map

Summary tags and their priority come from the reviewed operational contract and
final suppression addendum. Positive eligible held duration alone supplies interval
reasons. A final zero-duration row never replaces them. Static omission precedes
empty input. Positive public fault precedes positive coverage; coverage compares
covered/active to coverageFloor. With neither, unresolved interval priority is
unknown_proof, unknown_context, unknown_reportability, arithmetic_unavailable,
missing_required_input, mode_delay, measurement_warmup, transition_history_warmup.
Predicate/arithmetic/window reasons are taken only from reportable unresolved
intervals per the final addendum. Deliberately suppressed-only active context gives
operator_suppressed unless stronger unknown proof/context/reportability competes.

fault/pass have reason=null. not_applicable has structural_unavailable,
operating_state_not_applicable or equipment_off. not_assessed has no_data,
insufficient_coverage, the unresolved tags above, operator_suppressed, no_coverage
or no_active_time. The precise original decision order is unchanged: omission;
empty; positive fault; positive coverage/floor; ranked unresolved interval reason;
suppressed-only; remaining positive active/no_coverage; zero-active known-running
unsupported; known off; otherwise no_active_time. structural_branch_unavailable and
input_ineligible are broader unitary/SZ policy tags, not emitted by this FCU batch;
they are intentionally absent from these FCU response enums.

## Structural no-fold projection and static collisions

After all static binding/parameter/window checks and payload shape/clock/optional
history-identity checks, structural omission requires NO history columns at all:
proof, suppression, mode, installed commands and predicate columns are all exempt.
This preserves the reviewed scripts/unitary_metadata.py bound_columns early empty-set
return. Required static binding fields/coherence still apply. V1's predicate-only
wording was incomplete. Do not derive row context from an omitted condition.

For N admitted timestamps, omitted result truth arrays contain Nnulls; summary is
not_applicable/structural_unavailable with zero contributions. Trace copies original
clock/held geometry, with Nnull structural states, selected S/R bank entries null/
nonready/structural_unavailable, transitionCount Nnull, rawReason Nstructural_unavailable,
and operatorSuppression Nnull. segments=[] is an explicit no-fold exception to the
usual positive held/event partition; no event or row detector value is fabricated.

All distinct-channel collisions are invalid_configuration at exact /unitaryBinding,
message `FCU binding is invalid.` Static consistency is checked after geometry,
before payload columns/clock, even when structural omission follows. Channels are
proof, suppression, served mode, each installed command and selected registry fixed
measurement/target roles. Deduplicate repeated references to the SAME physical role:
a fixed H/C operand and its installed command binding are one role. R/S/SP are fixed
measurement/target columns, not station-witness label lookup. All collisions use one
fixed path/message, so internal traversal cannot change public failure selection.

## Authority and projection limits

Scientific authority sections: original operational contract Binding and clock,
States and independent measurement banks, Timers and transition counting, Alarm-only
operator suppression, Summary and exact precedence; final review-addendum Suppression
precedence and actual hidden failures; precision addendum vectorShorthand. Exact
section/file hashes remain in the original packet witness inventory. The original
metadata bound_columns function supplies the structural-column convention, pinned
additionally in the v3 manifest. Diagnostic spellings, structural trace layout and
collision pointer are original OBA transport projections, separately reviewable;
no choice of an arbitrary string is permission to revise scientific behavior.
