# FCU scientific contract for native authors

Authority is the five literal FCU records selected from `spec/unitary/registry.json`
and the section/hash witnesses in the source-only manifest. New transport choices
are documented separately; they do not replace the reviewed science policy.
This document contains no evaluated detector examples or expected arrays.

## Classification and operation

Each observation has explicit own-equipment numerical operation status:0 off,1 on;
Boolean, text, null, nonfinite and other numbers are unknown. No command, temperature,
occupancy or diagnostic-state proof fallback. Both coils have explicit installed/
absent structural metadata. Installed command is current finite percent0..100;
invalid/missing evidence gives unknown context. Absent coils are structurally
inactive, never fabricated measured zeros. With complete command evidence, H>0,C=0
is heating1; H=0,C=0 neutral2; H=0,C>0 cooling3; remaining complete combinations
are known other4. These are FCU states, not canonical AHU state numbers.

Condition1 applies to all four known states and counts transitions. Condition2
applies in heating and requires heating installed;3 applies cooling and requires
cooling installed. Conditions4/5 apply neutral and require the relevant cooling/
heating coil and an own-FCU return sensor. Structural omission is separate from
present measurement holes. Registry expressions retain exact comparator signs,
operation order, current targets/commands and per-condition included fan correction.
Do not use absolute value, a fan-floor rewrite, feedback or zone-temperature alias.

## Independent measurement banks

Each declared S/R bank holds forward observations over [t_i,t_next), independently.
At t, its trailing window is [t-W,t), excluding current duration. Require complete
nonmissing held coverage of the entire window and known finite current measurement.
W=0 selects current measurement. Each bank has its own300s default/configuration.
Commands, targets, proof, suppression and mode timestamps are never smoothed.

Proof off/unknown and grid gaps reset all banks, confirmation and state history.
A hole resets only its own bank. Unsupported/unknown states, mode delay and alarm
suppression preserve other valid measurement history. Unknown/unsupported states
clear applicable confirmation. Supported-state changes preserve continuous raw-true
confirmation. Unknown state also restarts known transition history. Banks may not
fill from another role, source, previous mean or unselected context.

IEEE754 binary64 arithmetic follows ordered registry primitives; a nonfinite
intermediate makes its dependent value unknown. No reassociation, fused multiply-add
substitution or epsilon alters comparisons. The held mean follows the pinned operating-state Independent windows arithmetic:
scale is max absolute finite measurement among positive-overlap intervals; MAX is
1.7976931348623157e308. Scale0 returns positive zero. If scale<=(MAX/2)/W, sum
value*overlap chronologically and divide by W. Otherwise sum (value/scale)*(overlap/W)
chronologically, clamp that dimensionless sum to[-1,1], then multiply by scale.
The clamp corrects normalized convex-sum roundoff only, never sensor bounds or
predicate comparison tolerance. Complete coverage is checked first; current
zero-duration values do not contribute to scale. W0 bypasses averaging entirely.

## Mode/test controls and confirmation

Known mode evidence is the latest actual change across every served zone group,
not a diagnostic-state change or first observation. Future/nonfinite mode evidence
is missing at its original observation before holding it. Historical negative Unix
mode time remains valid. Missing mode history blocks assessment even in test mode.

Startup is fixed0s. Normal mode and alarm delays default1800s. Test commissioning
interval is [start,start+duration), start>=0, duration1..7200s, default7200; the
negative default start disables it. Test bypasses only mode and alarm delay, never
proof, missingness, independent-bank readiness, history, gaps or operator suppression.

Within an eligible60s held interval, split at known test start/end and mode-delay
expiry. Copy held normalized source evidence; do not re-normalize a formerly future
claim at an event or invent a new measurement/state transition. No event spans a
gap. Ordinary confirmation/startup deadlines do not create observations. At actual
observation/control event, first raw true starts its streak; false/unknown clears;
confirmed requires elapsed>=effective alarm delay. Zero delay is immediate. Test
expiry restores normal delay while preserving a genuinely continuous true streak;
mode restoration can make raw unknown and then clears confirmation normally.
The final original observation contributes no held time.

## Transition condition

Require one continuous known-running hour before verdict. Count actual diagnostic
changes in (t-3600,t], excluding the initial baseline; known other is countable.
Proof off/unknown, gaps and unknown state restart the history. The hour is fixed;
threshold is strict count>maxTransitions with published default7, not a hardcoded
constant when an admitted parameter overrides it. Control event copies cannot add
transitions. Source adjustment and OBA full-hour readiness are distinct authorities.

## Alarm suppression and summary

Per-condition suppression is numerical0/1; null/invalid is unknown reportability.
Raw and unsuppressed confirmation continue while suppressed or reportability unknown.
Public confirmed is null unless suppression is known false. Releasing suppression
may immediately report a matured true condition; a hidden raw hole clears its real
streak and cannot be repaired on release.

Only eligible positive held segments contribute duration. Active is known running
with applicable OR unknown state, including suppression and warmup. Known unsupported
state contributes no active duration. Covered requires known-unsuppressed reportability
and known raw; fault requires public confirmed true. Unknown proof adds no active
time and retains its reason. A final zero-duration row cannot replace interval reasons.

Summary precedence: structural omission first; then empty input no_data; positive
public fault wins; positive coverage uses covered/active>=coverageFloor (default0)
for pass, otherwise insufficient_coverage. Without coverage/fault choose interval
reason: unknown_proof, unknown_context, unknown_reportability, arithmetic_unavailable,
missing_required_input, structural_branch_unavailable, input_ineligible, mode_delay,
measurement_warmup, transition_history_warmup. The final operational addendum limits
predicate/arithmetic/warmup reasons to unresolved reportable intervals. If all active
known-context duration is deliberately suppressed, with no competing unknown proof/
context/reportability, choose operator_suppressed despite real hidden predicate
failure. Otherwise active with no earlier match gives no_coverage; zero active uses
known-running unsupported operating_state_not_applicable, then equipment_off, then
no_active_time. Fault/pass, not_assessed and not_applicable retain original meanings.
