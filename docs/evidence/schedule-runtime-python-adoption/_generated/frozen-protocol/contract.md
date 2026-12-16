# Closed request and output contract

This is a proposed language-neutral batch protocol for source comparisons, not a new public
runtime API. Its profile name is `openfdd-schedule-runtime-pg17.12-source-v1`; any change to
source pin, literal route, timestamp precision or missingness requires a new profile.
Objects below are closed: unknown members fail validation. Arrays preserve order.

## Request

Exactly `{profile, ruleId, equipment, timestampsUtc, columns, params, pollSeconds}`:

- `profile`: the exact name above; `ruleId`: one of the four uppercase inventory IDs.
- `equipment`: exactly `{id, kind, siteId, bindingWitness}`; all are nonempty strings.
  `kind` must be in this rule's registryEquipmentKinds in parameters/<slug>.json.
  IDs refer to one equipment, one tenant/site, one cadence and one supplied binding witness.
  Cross-equipment derivations, weather requests and implicit feeding-equipment proof are absent.
- `timestampsUtc`: nonempty array of RFC3339 strings ending `Z`, UTC calendar dates in years
  0001..9999, with exact microsecond representability. Extra fractional digits are accepted
  when every digit after the sixth is zero; nonzero sub-microsecond tails are refused.
  Values must be strictly increasing within this one equipment request.
  Reject offsets, leap seconds, duplicates, unsorted time, malformed or impossible dates.
  Native ingress must preserve integer microseconds; it must not round to whole seconds.
  These are proposed adapter admission limits, not upstream rule requirements. Original
  SQL can execute duplicate times, but LEAD/LAG and ROWS ordering have no tie breaker;
  the duplicate-dependent proof/cycle/hold order is underdetermined. PostgreSQL can also
  parse finer precision and round it; this adapter refuses nonzero sub-microsecond tails
  to preserve the submitted instant exactly. Duplicate timestamps across different
  equipment are valid and use separate requests; no cross-equipment uniqueness is imposed.
- `columns`: object whose permitted names are the union of registry and actual SQL roles in
  parameters/<slug>.json. Every supplied array has the timestamp count. Absent columns are
  explicitly materialized as typed SQL NULL arrays. A present all-null array stays distinct
  in request provenance, although the SELECT sees the same values. SQL's fixed-schema
  missing-column exception is thereby an adapter difference, not a screen verdict.
- Numeric role cells: null or finite JSON numbers representable as PostgreSQL float8.
  No strings, booleans, NaN or infinities; retain a decimal textual witness alongside the
  original JSON bytes externally. No magnitude-based conversion or clipping at ingress.
  Status duties outside 0..1 are accepted because SHORT-CYCLE explicitly clamps them.
  Other status/command comparisons retain source behavior for out-of-range finite values.
- `occupancy_status` alone accepts null, JSON number or string; booleans are rejected.
  Numbers are materialized as their decimal text; strings are materialized as supplied text.
  No normalization of case/whitespace before the source's own trim/lower. PostgreSQL
  `fdd.try_double` parsing (including finite/nonfinite strings) is source behavior; a native
  port must reproduce it or return a source_execution error, never silently treat it as null.
- `params`: closed object with this rule's registry parameter keys, finite JSON number values
  only, within the inclusive min/max in parameters/<slug>.json. Defaults resolve from the
  exact registry digits. Slider `step` is display metadata, not quantization. `comfort_low`
  may exceed `comfort_high`: preserve the source's empty band, do not reorder it. Count
  controls accept fractional values within ranges because the source renderer does.
- `pollSeconds`: finite number >=1. Source elapsed SELECTs do not consume a row-count
  approximation; this value remains provenance for renderer validation. Empty data are
  refused at this protocol boundary, rather than manufacturing an equipment output.

Resolve registry `confirm_seconds` to renderer `confirm_min = seconds/60`, preserving the
registry default. All other registry parameters map to their exact sql_placeholder.
Use the pinned renderer's `_format_value`: integer-looking values become integer literals;
otherwise Python float repr is retained. This batch does **not** call `_num` for ordinary
parameter replacement. In particular default comfort_low is literal `20.5555556`, not
`20.555556`. Freeze the actual literal text and original PostgreSQL operand types in the
comparison receipt. Retain fixed constants: FAN_ON_MIN .05, MAX_GAP_HOURS 1,
MECH_AMPS_MIN 5 A, MECH_POWER_KW_MIN 1 kW, MAX_INTERVAL_SECONDS 900 s;
SHORT-CYCLE confirmation is zero. No global operational gate, occupancy gate, startup
suppression, weather fill, saved site zone band, retired controls, pressure inference or
extra tuner is available through this protocol. A saved band must become explicit params.

Source role units are authoritative (see parameters): temperature °C, status/start-stop
command dimensionless, satisfied share PERCENT 0..100, current A, chiller power kW.
For an SI-native card, use W externally for chiller power and divide by exactly 1000 in an
explicit ingest adapter, then compare to the source's 1 kW. Preserve both original units
and adapted bytes; do not relabel kW as W. No card is authored in this packet.

## Success

Exactly `{profile, ruleId, equipmentId, summary, trace}`. profile and identities echo the
request. `summary` contains exactly the source SELECT columns except equipment_id:

| Rule | Summary fields |
|---|---|
| SCHED-1 / MOTOR | fault_hours, covered_hours, fault_pct |
| SCHED-247 | fault_hours, covered_hours, fault_pct, window_hours, proven_on_hours, proven_off_hours, unknown_hours, assessment |
| SHORT-CYCLE | fault_hours, covered_hours, fault_pct, assessment |

Durations are source hours, ratios percent. Numeric outputs are finite numbers or null
where explicitly allowed below. No rounding to two decimals and no generic pass/fail label.
`covered_hours` is nonnegative and never null. SCHED-1/MOTOR fault_hours is nonnegative
and never null, fault_pct null exactly when coverage is zero. SCHED-247 assessment is
`no_proof`, `insufficient_proof`, or `assessed`; the first two require null fault_hours and
fault_pct, while assessed requires numeric values. SHORT-CYCLE assessment is
`no_run_status`, `insufficient_trend`, `coarse_floor`, or `assessed`; the first two require
coverage 0 and null fault outputs. Unassessed zero coverage is never physical health.

`trace`: exactly `{timestampUtc, raw, confirmed, heldSeconds, countedSeconds}` arrays,
each with the input count. Timestamps echo the inputs. `heldSeconds` is the physical valid
forward delta or zero; `countedSeconds` is its rule-specific covered contribution. raw and
confirmed are booleans; SHORT-CYCLE uses false at missing proof rows and confirmed=raw.
SCHED-247 uses raw=false for every row when unassessed or nonqualifying; no tri-state
unknown is invented. Source SQL exposes summary only; trace is derived review evidence
from the documented CTEs and must be checked separately before Level 2 admission.
For SC the proof-neighbor held_s used to measure a cycle is a separate intermediate and
must not be confused with the all-history `heldSeconds` used in the final sum.
Compare summary numbers with an explicit per-case tolerance; compare trace bits and
microseconds exactly. Source SQL numeric arithmetic and float8 casts are preserved,
including refusals and overflow; no Python/Rust algebraic rewrite earns parity by itself.

## Failure

Exactly `{profile, ruleId, error}`; error is exactly `{kind, path, message}`.
`kind` is `request_shape`, `timestamp`, `column_shape`, `value`, `parameter`,
`binding`, or `source_execution`. `path` is a JSON Pointer (empty for whole-request
failure); message is a stable original explanation, not leaked database connection text.
Invalid input returns no partial series or summary. Source numeric overflow, failed casts,
SQL type errors and other SELECT failures return source_execution, never healthy zero.
Validation order: object/key/profile/rule shape; equipment; timestamps; columns and cells;
params; pollSeconds; source execution. Within a phase use request field order above,
role names lexicographically and array indexes ascending, returning the first error.
Missing required-role columns are accepted as typed null for this source profile; their
lack of physical assessment is disclosed in semantics.md. A future public API may use
stricter binding validation but must name and demonstrate that adapter difference.
