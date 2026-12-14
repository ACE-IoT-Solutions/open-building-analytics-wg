# C7 operational policy: oba-g36-fcu-sz-60s-v1

Pre-native contract and hand-oracle checkpoint. The source inventory remains the
immutable C7 intake921c1929 and independent peer b7842a1b. This is a distinct OBA
operational policy for five FCU and fourteen SZ conditions; it changes neither
canonical0.2 G36 nor0.3 Source semantics. No cards, schemas or kernels exist here.
Source-derived equations, applicability and family defaults remain those in the
intake. The rules below resolve operational details not fully specified there.

## Binding and clock

Bind one explicit hardware equipmentId. Reserved equipment_id strings, if present,
must match exactly, preserving labels such as01 versus1; no inferred aliases.
Each installed coil has its own current command column; an absent coil is explicit
structural metadata, not a measured zero. Contradictory bindings reject configuration.
A structurally unavailable condition is not_applicable/structural_unavailable;
its absence does not disable unrelated conditions. Present null cells are row
unknown, never structural absence. Structurally required columns must exist.

Operation proof is an explicit own-equipment numerical status with values0/1.
Boolean/text/nonfinite/other numbers are unknown proof. No command, occupancy,
temperature or classifier fallback is permitted. Controller fraction commands
must be explicitly converted to percent; current coil/damper commands have finite
0..100 domain. Missing installed command is unknown classifier evidence.

Initial observations have a common supplied60s grid anchored at the first UTC
observation. Strictly increasing finite UTC clocks are required. A60s step is an
eligible held interval. Missing integer grid steps are gaps: no interval is
invented, and the destination starts fresh banks, confirmation and state history.
Off-grid steps reject input before evaluation; no resampling, nearest-grid snapping,
interpolation or automatic per-point adjustable sampler is implemented. The last
row has zero duration. Duplicate/backward timestamps reject structurally.

## States and independent measurement banks

FCU has heating1, deadband2, cooling3 and known-other4. Full finite command evidence
selects normal states using strict positive/zero comparisons; simultaneous heating
and cooling is known-other4. Explicit absent coil is structurally inactive during
classification and retains absent provenance. Missing/invalid evidence is unknown,
never other. SZ uses the explicit common-OA topology and current constant-or-column
minimum endpoint. Unique matches select1..4; complete no-match selects known-other5;
overlapping matches are unknown/ambiguous, including endpoint100 overlaps.
Supplied states need this policy's classifier identity and qualified source binding;
they cannot manufacture commands needed by a predicate. FCU/SZ state numbers are
not interchangeable. Diagnostic-state transitions are not served-group mode changes.

Each declared temperature has its own full held-time mean, default300s. Current
required measurement must also be finite. A hole affects only its bank; other banks
continue across missing unrelated operands, unsupported/unknown states, mode delay
and alarm suppression. Proof off/unknown and sampling gaps reset all banks/history.
State unknown clears transition history and applicable confirmation, not valid
measurement banks. Known unsupported states preserve banks but clear confirmation.
A supported-to-supported change preserves a continuous true streak.

## Timers and transition counting

Startup delay is zero. Mode delay and confirmation each default1800s; test duration
is7200s, with the existing explicit OBA1..7200s cap. Sensor allowances0..20K and
nonnegative finite delays/windows are OBA API bounds, not published source ranges.
Latest actual served-group mode-change time must include every served group. Future
or nonfinite original evidence is missing before any held event copy. Negative
historical Unix time is valid. Missing mode evidence blocks raw even in test mode.

Test interval[start,start+duration) bypasses only mode and confirmation. It does not
prove operation, repair gaps/holes, complete means/history or override suppression.
Eligible60s intervals may contain held control events at test start/end and known
mode-delay expiry. These are not new sensor observations or diagnostic transitions.
No events cross gaps. Ordinary confirmation deadlines remain sample/event observed.
Raw true continuity survives test expiry; normal delay immediately resumes.

Transition events use(t-3600,t], first known state as baseline, no invented predecessor.
Require a full continuous known-running3600s history before either transition verdict.
Proof off/unknown, gap or unknown state restarts that history. Known-other is a real
countable state: FCU transition condition applies1..4; SZ applies1..5. This full-hour
readiness and endpoint convention are OBA choices. Count>7 is strict by family default.

## SZ6 method and three-valued OR

Static method is thermalRatio or airflowStation, with no runtime fallback. Both share
a known-true averaged R/O separation guard. Guard false is input-ineligible/raw null,
not healthy; guard unknown is unknown. Distance branch uses the R/M/O means. Thermal
fraction uses CURRENT R/M/O and exact nonzero denominator. Station fraction uses only
the explicitly selected current OA station/total-flow inputs. Both percentage paths
use current active minimum OA demand over that same total. Preserve literal operation
order, percent scale and unbounded finite fractions; no clamp, epsilon or hidden flow
limit. Total must be positive and active minimum nonnegative; minimum may exceed total.
Derived total additionally needs current fan speed and MaxCoolSpeed in the same percent
scale, positive MaxCoolSpeed and positive design cooling airflow. A zero derived total
is ineligible. Measured total and source-derived fan total are distinct bindings.

After known-true shared guard: true OR unknown is true; false OR unknown is unknown;
false OR false is false. Nonfinite arithmetic makes only that branch unknown; another
known-true branch may still establish fault. Unselected fraction method is inactive,
not a missing role. Thermal selected without structural MAT rejects binding. Station
selected without structural MAT retains a structurally unavailable distance branch:
known station true can fault; station false cannot prove healthy. No automatic deletion
of that branch and no MAT/SAT station alias. Structural absence and row hole have
separate diagnostics. This branch-local readiness must precede no blanket all-required
predicate gate. All other predicates retain their explicitly declared current readiness.

## Alarm-only operator suppression

Per-condition numerical0/1 suppression is separate from proof and test mode; other
values/null mean unknown reportability. Raw, banks and unsuppressed confirmation
continue while suppressed or suppression-unknown. Public confirmed is null when
suppressed/unknown; otherwise equals unsuppressedConfirmed. Releasing suppression can
report an already continuously true condition immediately. There is no artificial
new confirmation delay. Expose suppression and unsuppressedConfirmed diagnostics.
Unknown raw clears the unsuppressed confirmation streak under the ordinary policy.

## Summary and exact precedence

Use eligible positive held intervals only. Active is known-running time whose state
is applicable OR unknown (unknown cannot prove exclusion), including suppression,
mode/mean/confirmation warmup. Known unsupported states are excluded. Unknown proof
adds no active time but retains unknown_proof evidence. Covered requires reportability
(suppression known false) and known raw. Fault requires public confirmed true.
Suppressed time never creates covered/fault and never disappears from active.

Decision order:
1. Empty input =>not_assessed/no_data.
2. Positive public fault =>fault/null reason, regardless of unresolved intervals.
3. Positive covered time =>pass if covered/active >=coverageFloor (default0), otherwise
   not_assessed/insufficient_coverage. Covered includes raw-known confirmation waiting.
4. With no covered/fault, choose unresolved positive-duration reason in this order:
   unknown_proof, unknown_context, unknown_reportability, arithmetic_unavailable,
   missing_required_input, structural_branch_unavailable, input_ineligible, mode_delay, measurement_warmup,
   transition_history_warmup. Status is not_assessed. Reasons are interval evidence,
   not overwritten by the final zero-duration row. Suppressed intervals do not add
   missing/warmup reasons merely because no public alarm is reported.
5. If active>0 and every such interval has known suppression=true (with no stronger
   unresolved reason above), use not_assessed/operator_suppressed.
6. With active>0 and no earlier match =>not_assessed/no_coverage.
7. With active=0, known-running unsupported intervals =>not_applicable/
   operating_state_not_applicable; otherwise known off =>not_applicable/equipment_off;
   otherwise =>not_assessed/no_active_time. Unknown proof/context reasons in4 win first.

Structural omission is decided before row summary. Unknown applicability cannot
become unsupported. Suppression applies only to applicable alarm channels and cannot
hide unknown operation/context. Arithmetic/missing/warmup evidence from an unsuppressed
interval outranks suppressed-only evidence from another interval. These projections
are OBA policy, not a new claim of complete licensed-guideline implementation.

## Evidence limits

All JSON records are hand-authored abstract operational oracles, not generated FDD
expectations. Trace predicates are explicitly supplied hand inputs where stated;
they do not implement the19 source equations. Independent source/oracle review must
precede cards, schemas and native implementations. Qualified physical station roles,
SZ cooling target, family defaults and no-fallback binding remain mandatory.
