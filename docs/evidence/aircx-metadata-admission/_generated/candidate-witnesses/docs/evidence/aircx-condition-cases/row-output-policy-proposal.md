# Proposed row and collector serialization clarification

This is an OBA output-policy proposal before whole-condition expectations, not a
new PNNL claim or an implemented detector. The approved daily primary-reason order
and all 121 abstract source/operational controls remain unchanged.

## Selected results and mandatory qualification work

`completedRecords` emits only the selected condition's `collectorIds`. The sensor
condition therefore emits mixing and fully-open results; a downstream economizer
condition emits its own completed bank only. Its mandatory sensor work still runs
in full and is observable through qualification, latches and pass-at ticks on every
row. It must not be omitted merely because sensor outcomes are not selected.

`pendingState` and `abortedBanks` may name the union of selected collectors and
mandatory sensor collectors, ordered mixing, fully-open, then selected downstream.
This reports actual parent bank custody without fabricating unselected leaf
verdicts. Completed records order by numeric closure tick, then fixed collector
order. Date closure precedes destination-row processing.

## Observation field meanings

`parentEligibility` is current full-parent input/proof qualification. `proof` stays
separate. `collectionEligibility` describes the selected condition's collector,
not every parent collector: `sensor_blocked` never stops mandatory sensor tests.
`dailyEligibility` is the selected daily stream's tri-state; it is null for ordinary
window conditions rather than an invented unselected-day assessment.

Proposed parent resolution:

- Air: unknown proof is unknown. Known ON or OFF needs all required current parent
  means; an unknown mean makes the parent unknown. Otherwise the parent is eligible
  for its schedule/day path. OFF excludes an ordinary collector, while a selected
  daily collector still needs that complete parent. This preserves the existing
  air OFF-plus-missing daily control.
- HW: known OFF excludes before reading other measurement means; unknown proof is
  unknown. Known ON requires every global mean before envelope comparisons. Any
  unknown required mean is unknown even if another mean is known outside. Fully
  known outside is excluded; fully known inside is eligible. DP-only OAT remains
  selected-leaf evidence, never a temperature/daily global requirement. A missing
  DP-only OAT can leave the base parent eligible while the DP collector is unknown.
- Economizer: known OFF excludes and unknown proof is unknown. Known ON requires
  complete current parent means and valid global ranges/separation. Known outside
  is excluded; unavailable required arithmetic is unknown. Off/missing/gap still
  preserves failure latches while invalidating positive qualification.

An optional target never gates an ordinary parent/leaf. A selected target-reset
stream with absent or unavailable target has unknown daily eligibility and records
missing-evidence quality; other streams are not implicitly missing. A physically
absent target has no invented cohort ID or numeric measurement. Unknown status
members do not invalidate an explicitly resolved any-one-ON proof.

## Row reason and skipped arithmetic

The single row reason explains current admission first: proof_unknown, required
arithmetic_unavailable or missing_evidence, then known proof_off/outside exclusion.
For an otherwise eligible row, record data_gap when it resets collection; otherwise
use selected-target unavailability, ordinary OFF/warmup, sensor qualification or
leaf-applicability reason, then null when collecting normally. Arithmetic failure
is explicit when actually attempted; a skipped mean is not an overflow. Latches,
proof state and unavailable cohort IDs remain separate even when another reason is
primary. Daily completed quality retains all its flags and uses the already frozen
`data_gap → incomplete_day → missing_evidence → no_eligible_data → insufficient_count`.

Known unoccupied air remains a valid daily observation. HW known exclusion does
not inspect absent targets or create missing evidence. Numeric values in records
exist only for calculations actually performed; a skipped component/metric keeps
not_evaluated qualification without a fabricated zero or Boolean result.

## Pending timers and counts

A nonempty retained bank is pending. An actually running startup/stabilization
clock with no accepted samples may have null bounds and a warmup/window_pending
reason; no sample timestamp is invented. Inactive empty collectors are omitted.
Only nonempty interrupted banks produce abort records. EOF never completes a
pending ordinary OLD bank or a local date. Bounds on ordinary/abort banks describe
accepted samples; daily bounds describe observed samples with separate eligible
and target counters. A range diagnostic can remain known on an unassessed day.

## Count percentages

Use the displayed count-percentage order `(100.0 * binary64(ONcount)) /
binary64(unoccupiedCount)` for daily and hourly run percentages. Empty denominator
is unobserved/null before any division. Thermal/zone fraction means retain the
separately frozen per-row ratio → ordered temporal mean → multiply100 order.
Repeated local hours retain distinct UTC/offset buckets; nonexistent hours are not
fabricated observations.
