# Native diagnostics ABI proposal, not frozen

Status: Root adopted field names, decimal-string occupied elapsed microseconds,
peak/crossing/reset rules on 2026-12-15; independent review and rich goldens remain pending. No native
candidate or rich golden corpus exists. Current 72 expected files remain unchanged
projections selecting only upperCusum/lowerCusum from richer native diagnostics.

The preserved `frozen-candidates/schema-boundaries.md` requires current error and
normalized score, signed sums, raw/confirmed, reset reason, occupied warmup state,
crossings and peaks. These requirements must survive native admission.

Proposed diagnostics fields:

| Field | Type and interpretation |
|---|---|
| error | SI error binary64 or null per original observation |
| normalizedScore | binary64 z or null; null on forced-zero command branch |
| upperCusum, lowerCusum | finite binary64 per row, signed lower; clamped/reset +0 |
| rowReason | null or unknown_occupancy, unoccupied, occupied_warmup, missing_required_input, input_ineligible, arithmetic_unavailable; null whenever raw is known |
| resetReasons | ordered unique per-row actual evaluated reasons; gap first, occupancy next, channel only after warmup readiness |
| occupiedState | unknown, unoccupied, warmup, ready per row |
| occupiedElapsedMicroseconds | exact nonnegative decimal STRING since known occupied onset, otherwise null |
| upperCrossing, lowerCrossing | booleans for current strict directional false-to-true comparison |
| upperPeak, lowerPeak | max upper/min signed lower over all original observations, including zero-hold endpoint |
| upperCrossingCount, lowerCrossingCount | exact integer counts including endpoint crossings |
| unknownOccupancySeconds | positive held unknown-occupancy duration; excludes gaps and endpoint |

Adopted resetReasons vocabulary: clock_gap, unknown_occupancy,
unoccupied, occupied_warmup, missing_required_input, input_ineligible,
arithmetic_unavailable, commanded_open_reset. A gap appears at its destination. No invented initial-state reset flag is required. Occupied_warmup means chart remains reset,
including each warmup observation; no channel inputs are evaluated then. Reasons
are an ordered unique list, clock/occupancy before channel, so simultaneous causes
are retained. rowReason expresses the branch preventing assessment rather than
replacing reset history. Warmup is the actual branch keeping chart state reset; channel inputs are not inspected.

Proposed crossings compare each current directional threshold result to previous
result; any reset makes the previous result false. Unknown/reset rows themselves
report false crossings. An eligible repaired row may cross directly from zero.
Crossing flags/counts and peaks describe observations, independent of held fault
seconds. Resets never erase batch peaks/counts. Root adopted empty/unavailable histories with
peaks0 and counts0, with every row array empty. Reset rows themselves have false crossing flags. rowReason is null for forced-open
knownfalse; commanded_open_reset is recorded only in resetReasons. No count is a physical fault count.

Precision: preserve binary64 arithmetic and all intermediate finite checks with the
adopted operation order. No rounded chart values or approximate crossing epsilon.
Warmup uses exact integer microticks, compared to3,600,000,000. Root adopted
nonnegative decimal-string occupiedElapsedMicroseconds (null outside known occupied
state), preserving exact fullcalendar duration beyond JavaScript safe integers.
Held summary seconds are ratios of exact counted ticks to1,000,000, converted once
to binary64; no ordinary sample resampling or final hold is added.

Existing hand-fact inventory:

- `operational-witnesses/cusum.json`: positive-strict/negative-strict and
  repeat-crossing-without-reset explicitly give upper/lower crossing counts;
  equality/slack/direction/recovery/reset traces determine directional facts.
- `operational-witnesses/normalization.json`: explicit signed x/mu/sigma/z,
  invalid numerical and unrepresentable arithmetic distinctions.
- `operational-witnesses/occupancy.json`, `gaps.json`, `missing.json`, `reheat.json`:
  occupied onset, first-hour exclusion, channel-only and all-channel resets,
  forced error0/znull with missing temperatures, and repaired observations.
- `operational-witnesses/summary.json`: unknownOccupancySeconds,
  final-alarm-zero-duration crossing and independent held fault time.
- All original 72 whole histories give S/T/raw/confirmed, including nine
  no-series clock refusals. Original tail error/z fields vary by case; they must
  be inventoried rather than silently filled by a candidate. Peak values can be
  hand-read from existing literal sums but were not generally serialized as peaks.
- New frozen hand discriminator explicitly gives error0/znull on seven eligible
  command-positive rows. Incorrect normalization is independently distinguishable.

This is a complete feature proposal, not a claim that every rich field already has
an independent whole-history golden. New full diagnostics expectations require a
separate hand-authoring and review step before comparison against candidates.

Root further adopted atomic directional updates: failed rows update neither peak
nor crossing count, reset both sums, and retain already computed finite error/z.
Forced-open rowReason is null, resetReasons uses commanded_open_reset. Version is
`diagnostics.diagnosticsVersion = "oba-vpacc-diagnostics-v1"`.
Root adopted validSampleCount: number of original observations with known
rawBoolean, including forced-open and zero-hold endpoint rows. This batch-global
aggregate retains history across resets and is not proof of input completeness or
health. This explicitly closes the older source policy-question proposal.
No richer numerical golden arrays have been generated from these fields.
