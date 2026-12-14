# Evaluation semantics 0.2.0

## Input and numerics

Evaluate one equipment at a time. Rows contain `timestamp_utc` in ISO 8601 UTC (suffix Z or +00:00)
and scalar columns named by card roles. Timestamps must strictly increase; duplicates, non-UTC
and decreasing rows are input errors. Do not sort, interpolate or deduplicate. An empty input
returns empty series and `not_assessed` with reason `no_data`. Example: timestamps 0, 60, 60
are invalid, while 0, 60, 125 are valid.

Use IEEE-754 doubles. Empty cells, null, NaN and infinities are missing. Missing required evidence
makes raw and confirmed null; it never means false. Invalid parameter names, bounds or types are
input errors. Role `allowedValues`, when present, is an exact numeric whitelist; a nonmember
(including a fractional state code) is missing evidence, never coerced or rounded. FC4 accepts
operating states 1, 2, 3, 4, 5 only. Comparisons are exactly the strict or inclusive comparisons in the card. Example:
pressure 225, target 250 and tolerance 25 gives `225 < 225`, false.

## Time and gaps

A sample holds forward over `[t_i,t_(i+1))`. The last sample has zero duration, although it still
has raw and confirmed outputs. A forward interval longer than `maxGapSeconds` contributes no
active, covered or fault time. Reset history and confirmation at the next sample after such a
gap, and start anew using that next sample. The sample before the gap keeps its instantaneous
series value. Example: 0, 60, 4000, 4060 with maxGap 3600 has 120 seconds of eligible time.
Intervals equal to maxGap are valid.

## Ordered stages

1. **runProof**: if the declared status role is present, it is authoritative, including a null.
   Only if the status role is absent from the card may its declared command fallback be used.
   Running is a value strictly above 0.05. Cards use status 0/1 and command percent 0–100.
   Example: status 0 overrides command 100. Unknown proof is unassessed; false proof is inactive.
2. **holdoff**: start a timer at the first running sample, or after a false/unknown proof or data
   gap. Suppress until elapsed time is at least `holdoffSeconds`. AHU diagnostic operating-state
   transitions do not restart startup holdoff; served-zone-group mode suppression is separate.
   Example: start at 0 with holdoff 120 suppresses samples at 0 and 60, and permits 120.
   This startup holdoff is separate from zone-group mode-change suppression below.
3. **smoothing**: retain held-forward raw observations. A trailing mean at t over `[t-W,t)` is
   sum(value × interval overlap)/W, requiring complete nonmissing coverage of that whole window.
   The current sample contributes no time yet. With W=0 use the current observation. Smooth only
   the roles explicitly listed in the card; setpoints and fan commands remain current values.
   Example: values 100 at 0, 200 at 60, 300 at 120 give a 120-second mean of 150 at t=120.
   Independent windows use the bounded-integral/max-scale arithmetic specified in
   [operating-state.md](operating-state.md); the mathematical mean is unchanged.
4. **predicate**: evaluate the typed logic tree with the processed role values. Missing any required
   role, even a short-circuited branch, yields unknown. A missing required input resets all window
   history; the next complete row starts a fresh window. A known false gate also clears history. Missing a predicate input while run proof stays true
   does not restart the activation/holdoff timer; that timer is independent of window history.
5. **confirmation**: first raw true starts a streak at t. Confirmed is false until a later sample
   t' with `t'-t >= confirmationSeconds`; then it is true. Zero delay confirms immediately.
   Raw false gives confirmed false and clears the streak. Raw unknown gives confirmed null and
   clears the streak. Count only forward intervals whose confirmed sample is true, never earlier
   intervals retroactively. Example: raw true at 0, 60, 120, 180 and delay 120 yields confirmed
   false, false, true, true and 60 fault seconds (the last sample has no interval).
6. **coverageFloor**: `coverageFloor` is a fraction in [0, 1]. If coveredSeconds/activeSeconds is
   below this fraction, report not_assessed, reason `insufficient_coverage`, and faultSeconds=0.
   Preserve the series. With 60 covered of 120 active, a floor of .75 fails; .5 passes.

Window warmup makes raw unknown but does not discard otherwise complete input history. Holdoff
suppresses predicate output, but complete observations may accumulate in window history while
running. All stages use UTC elapsed seconds, not row counts. Slice stage order is explicit in
cards; implementations must not infer a different sequence from the family name.

## G36 mode-change suppression and bounded commissioning

These stages are explicit in G36 cards; original sensor-flatline cards do not inherit them.
`zone_group_mode_last_changed_at` is a required UTC Unix-second timestamp: the latest actual
zone-group mode-change time across **all** groups served by the AHU. The binding computes the
maximum over their known change timestamps. If any served group's history is unknown, the
aggregate is unknown. Do not use first observation as a change, confuse the seven zone-group
modes with five diagnostic AHU states, or substitute the AHU's own diagnostic transitions.
The vectors' historical 0 timestamp is authored known history, not a production fallback value.

For example, served groups last changed at 100 and 140: the aggregate is 140. With ModeDelay 60,
suppression remains through timestamps below 200 and ends exactly at 200. This includes a change
before the first input row: the first row does not restart or erase that actual change time.
The aggregate must not be later than its original observation timestamp; future or nonfinite
values are missing evidence. Normalize an invalid value to missing **before** holding it forward:
a virtual control event cannot rehabilitate a formerly future claim without a fresh observation.

The mode-change stage runs after input collection/smoothing and before the predicate output.
When `now-last_changed < modeDelaySeconds`, return raw/confirmed null but retain complete input
history, and clear the raw-true confirmation streak. A mode change is not a data gap. Active time
continues while proven running; suppressed time is uncovered. The default 1800 s is sourced to
public Addendum u's Table 5.16.14.7 and amended §5.16.14.11(b).

Commissioning parameters are `testModeStartedAt` (UTC Unix seconds, default −1 disabled) and
`testModeDurationSeconds` (default 7200, range 1..7200). Test mode is active exactly on
`[start,start+duration)`, provided start>=0. Public Addendum u amended §5.16.14.15 temporarily
zeros the distinct mode-change and alarm delays; normal detection resumes at expiry. Therefore
this override bypasses **only** mode-change suppression and confirmation delay. It never
bypasses run proof, unknown/future inputs, gap resets, startup holdoff, full-window warmup or
coverage floors. Ordinary delay values are restored exactly at expiry, never indefinitely.

Keep actual mode-change timestamps and the true streak while test mode is active. Restoring a
normal confirmation delay does not erase a still-continuous raw-true streak: if raw true began 0,
test ends 120, and normal delay 180, confirmed becomes false at 120 and true at 180. If restoring
mode suppression makes raw unknown, confirmation resets as usual. These restoration edges are
explicit OBA resolutions of the source's parameter-override behavior, tested by hand-derived
vectors; they are not copied source examples.

## Control-timer events between observations

A bounded override must not remain active beyond its expiry merely because input sampling is
sparse. Before evaluating each original eligible forward interval (duration<=maxGap), insert
virtual observations at known test start, test expiry and mode-suppression expiry strictly inside
that interval. Copy the held, normalized role values from the original observation; order and
deduplicate event timestamps. Never insert any event across an original oversized gap. Only a
valid, nonfuture mode-change claim can schedule its suppression expiry. Events at an original
row timestamp share that original observation rather than adding a duplicate row.

Evaluate all stages on this expanded timeline and integrate summaries over it. Per-sample raw,
confirmed and input diagnostics contain only the original input rows; a separately returned
timeline may expose original/event rows for teaching. An event can therefore contribute fault
time even when neither adjacent original confirmed value is true. For example, original rows 0
and 300, raw true throughout, confirmation 240 and commissioning active [60, 180) give 120 fault
seconds: the virtual start confirms at 60; expiry 180 restores normal delay; original 300 confirms
normally but has no forward duration. Covered and active duration are 300.

Ordinary confirmation and startup-holdoff deadlines do not independently synthesize observations;
they retain the next-observation contract above. A known control event does evaluate confirmation
at its event time, however. Example: a 90 s test ends at 90 between original rows 0 and 300 while
normal confirmation 180 applies. The output confirms during[0, 90), then remainsfalse through 300,
where a new evaluation sees the old unbroken streak. This distinction is deliberate and shared
by all native runners. A virtual event is not a new physical change for transition counting.

## Summary

`activeSeconds` sums valid forward intervals with running proof true, including holdoff, window
warmup and missing predicate inputs. `coveredSeconds` sums active valid intervals with raw true
or false. `faultSeconds` sums active valid intervals with confirmed true, except coverage-floor
suppression above. All durations are nonnegative. Missing proof contributes no active time.

Status precedence: no rows → `not_assessed/no_data`; all proof values known false →
`not_applicable/equipment_off`; no active elapsed interval → `not_assessed/no_active_time`;
no covered elapsed interval → `not_assessed/no_coverage`; insufficient coverage → as above;
positive faultSeconds → `fault` with reason null; otherwise → `pass` with reason null. A single
running sample cannot establish a pass because it has no covered interval.

Series raw and confirmed are boolean or null. Summary always has `status`, `reason`,
`faultSeconds`, `coveredSeconds`, `activeSeconds`. No unknown time is counted as pass.

## Stateful operators

Stateful windows require complete input history spanning W seconds since the latest reset.
Window timestamps are `(t-W,t]` for events, and `[t-W,t)` for held-forward measurements.
`countTransitions(x,W)` counts unequal consecutive known values with the new value timestamp
in `(t-W,t]`. The initial value is not a transition. At t=3600, a transition at 0 is excluded;
one at 60 is included. `startsPerWindow` counts only false-to-true transitions with this rule.

`rollingRange(x,W)` is max minus min of values with positive held-forward overlap with
`[t-W,t)`, excluding the current value; `rollingMean` is the time-weighted mean above.
`rollingStd` is population deviation sqrt(sum(duration × (value-mean)²)/W). Example:
equal 60-second intervals at 2 and 4 give mean 3, range 2, std 1.
`delta(x)` is current minus previous value; `rateOfChange(x)` divides it by elapsed seconds.
The first observation and a reset give null. Example: 2 at 0 and 5 at 60 give delta 3, rate.05/s.
`heldFor(test,D)` uses the same confirmation timer and resets on false or unknown.

`cusum(x,k,h)` maintains positive=max(0, positive+x-k) and
negative=min(0, negative+x+k) per valid observation, initialized at 0; returns true when
positive>h or negative<−h. k and h are nonnegative normalized sample quantities. Missing resets
both accumulators and yields null. A card must explicitly describe normalization and occupancy
reset. Example x=2, 2, k=1, h=1 gives false then true. This operator is sample-based by design;
its sampling frequency is a card requirement, not an inferred duration.

## Batch and streaming

Streaming is a left fold over ordered rows with state: previous timestamp/proof, activation time,
complete-history deque, prior state values, transition deque, raw-true start, and accumulated
summary durations. Delay accounting for the last row until the next row supplies its interval.
Finalization supplies zero duration for that last row. The next physical row first determines
whether the previous interval was eligible and which known control events it contains; expand
and fold those events before folding the new physical row. Example: feeding 0, 60, 120 individually
must yield the same series and totals as the three-row batch. Gaps reset state only at the next
row, as stated above. Arbitrary chunking does not change results.

## Deliberate variants and current limits

Open-FDD's instantaneous comparisons and clock-hour counts are separate cards from the G36
averaging and trailing-hour interpretation. APAR's operating modes and exponentially weighted
averages require separate cards; no implicit family defaults apply. The slice G36 cards use the public Addendum u and accepted representative Open-FDD source,
with LBNL Buildings as a control-structure/operator witness. Startup holdoff is explicitly
zero independently of the sourced zone-group mode-change suppression stage. That distinct
stage and the bounded commissioning override are implemented as specified above. Their binding
and sparse-event behavior is explicit OBA semantics, not an assertion of universal guideline compliance.

## Opt-in diagnostic-state applicability

Cards with legacy smoothing.roles/secondsParameter retain the complete 0.1 behavior above.
The smoothing.windows shape independently selects the continuous per-role policy defined in
[operating-state.md](operating-state.md): independent continuous measurement windows, distinct
current required-input validity, explicit unknown/unsupported/off handling and eligible active-time
summary rules. operatingStateGate is separately optional: without it, state eligibility is
unconditional and no operating_state input is required. A gate requires the windows shape,
but windows do not require a gate. Commissioning never bypasses a declared state gate.
The original 39 classifier and 18 stage examples were independently reviewed before native code; subsequent edge cases have literal hand
derivations and are listed in the separate fixture corpus.

## Qualified operands and input eligibility

The additive 0.2 [staged operand contract](staged-operands.md) permits explicit
current/processed role references and a separately typed inputEligibility expression.
False or unknown eligibility preserves banks/activation/active time while clearing
confirmation and withholding coverage. Commissioning does not bypass eligibility.
Absent fields preserve all existing card behavior. Native support is a separate
implementation/conformance claim.
