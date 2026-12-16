# OA-1 source and physical review before oracle execution

Source repository: Open-FDD, exact commit
`16b34032255f76fc4ff527c094c1b63f6f7085bd` (MIT).
This packet is independent source/hand preparation, not a candidate, card,
schema, binding approval, capability or conformance promotion. No source renderer,
PostgreSQL query or detector was run before authoring these expectations.
Educational screening is not commissioned ventilation control or a health verdict.

## Primary witnesses and adoption boundary

Paths below are relative to the frozen intake
`docs/evidence/openfdd-remaining-source-intake-20261215/upstream/`.

- Primary `sql/fdd/postgres/rules/oa1_low_oa_frac.sql`, all137lines,
  SHA256 `7db4058d74d05948632faf1f33545bf214fb6ca8f95681bae9f30c81b2485695`.
- `sql/fdd/render_rule.py`135–174 selects/validates controls;179–205 maps
  values and row windows;231–237 substitutes numeric literals with `_format_value`.
  `_num`'s six-decimal sensor-sweep route is not OA-1's substitution route.
- `sql/fdd/tuning_catalog.json`, exact OA-1 object (the separately pinned
  `tuning/oa-1.json` locator copy); `runtime_defaults.json` fixes FAN_ON_MIN=.05,
  MAX_GAP_HOURS=1 and the unused active-coverage floor5. OA-1 internal startup is10min.
- `sql/fdd/input_contract.sql`1–6: source temperatures in Celsius, fraction
  commands0..1, boolean samples0/1, history timestamp with time zone and numeric
  role columns DOUBLE PRECISION. Wide columns remain present when values areNULL.
- `sql/fdd/registry.yaml`3272–3348 preserves the separate registry contract.
  Its confirm_seconds900 is not the renderer control key confirm_min15minutes.
- `open_fdd/rules/cookbook_catalog.py`978–1028 describes status-before-command
  fraction proof;1379–1389 describes minimum handling;2151–2160 contains OA-1
  compute;3016–3022 registers its separate notebook/pandas parameters. They are
  separate witnesses, not assumed numerically interchangeable with SQL tuners.
- Intake `contracts/oa-1.json`, `clusters.md` minimum-oa section, role-bindings and
  source-pins preserve the navigation/ontology evidence. SQL is the adopted
  comparison target, not the short notebook equation or ECON-4.

## Physical roles and units: explicit hypothetical qualification

All three temperature series are declared to describe the SAME hypothetical AHU
mixing box: own return stream, own outdoor intake and the actual mixed stream.
OAT is an intake sensor, never web weather or a different AHU. MAT is not SAT.
The upstream vocabulary does not prove exact sensor placement, fully mixed air,
fan/coil heat exclusion or calibration. These are future physical binding review
requirements; this packet does not approve a real installation or invent a port.
Out-of-envelope MAT cases deliberately test source arithmetic, not valid physical
mixing assumptions. The simple temperature fraction has no source clamp or bias
qualification beyond the separation guard.

Minimum OA is source PERCENT0..100, not a0..1 fraction. Its subtraction margin is
percentage points. Supply fan status/command are own0..1 proof/fraction inputs;
normal hand equipment uses0/1. Intermediate numeric boundary probes are synthetic
SQL threshold witnesses, not claims that a binary BAS point measures fractions.
Resolved operating_status is supplied explicitly as hypothetical source-model
output. Its own-status/command/feeding-equipment derivation is NOT inferred here
from the fan or guessed topology. All work is scoped to one tenant/site/cadence;
the equipment-isolation case describes two separate qualified hypothetical AHUs.

## Exact scalar and null priorities

SQL9–10: global skip if require_run_proof>=.5 and COUNT(operating_status)=0,
OR no nonNULL fan status/command values anywhere in that equipment history.
One known0 prevents the corresponding global missing-data skip. Skipped outputs
are fault_hoursNULL, covered_hours0, active_hours0, fault_pctNULL.

SQL23–26: minimumNULL, below0 or above100 uses default15 directly, without margin.
A bound0 makes thresholdNULL. Positive bound uses max(minimum-margin,0).
Thus bound15/margin5 gives10, unlike unbounddefault15. A floored0 can still
fault an unclamped negative fraction; an explicit bound0 cannot.
SQL29–31: nonNULL status dominates command even when status0; command is fallback.
Fan on is strict>.05. SQL55 gates resolved proof at<=.05 when enabled, then fan,
startup, missing temperatures and separation<=guard. The ratio is
100*(MAT-RAT)/(OAT-RAT), strict<threshold, with NULLIF on the denominator.
Default guard is SQL/tuning1.222222, not an assumed infinite-precision fraction.

SQL65: active is0 for unknown fan. Otherwise proof disabled makes it1 even for
known fan-off; proof enabled makes it1 whenever operating_status>.05, including
known fan-off. Active is not fan-on or assessable-temperature time. Covered time
includes all accepted held intervals, even startup/off/null sensors/separation/
no-minimum rows. Zero fault therefore does not establish physical health.

## Timing and output arithmetic

Default poll300 and fixed startup600seconds give2rows, preceding1. Current row
counts, so the second sample is eligible after only300 elapsed seconds. It is a
sample-count holdoff, including at irregular timestamps; it is not silently
replaced by an elapsed600second gate. SQL42–45 includes missing/off as0.

SQL75–83 forward holds exclude nonpositive intervals, last-row no interval and
only gaps STRICTLY greater than3600. A long gap breaks confirmation but does not
reinitialize the earlier row-based fan startup window. SQL100–127 groups raw
streaks and sums current-inclusive accepted held seconds. Confirm900 includes
an entire held interval once that interval brings the prefix to900, including
irregular long-but-accepted intervals. CONFIRM_ROWS/POLL_SECONDS are derived
renderer plumbing but are not directly referenced by this template's decision.

Default seven rows at0..1800 by300: total held1800. M19,R20,O0 gives5%<15.
Raw row0 false for startup; rows1..6 true. True-prefix300,600,900 atrow3 confirms
rows3,4,5 (lastrow6 contributes0): fault900, covered1800, active1800, percentage50.
HealthyM16 gives20%, equalityM17 gives15% and strictcomparisonfalse.
All other supplied second totals and explanations are hand-authored in the short
case modules. Expansion only repeats stated inputs and divides stated seconds.
Exact rational outputs are retained beside JSON numeric approximations; original
PostgreSQL NUMERIC decimal rendering will be preserved, not silently rounded to
an invented canonical wire. Planned comparison tolerance is1e-15 hours and1e-12
percentage points against the independent rational, zero tolerance for keys,
nulls, equipment identity and expected refusals. No native candidate is evaluated.

The original SELECT returns ONLY equipment_id, fault_hours, covered_hours,
active_hours, fault_pct; no raw trace or health/status verdict is invented.
Empty history returns no groups. Expected row order across equipment is not
specified by GROUP BY; compare complete rows by equipment_id, preserving actual
source order in the captured oracle receipt.

## Controls and explicit unresolved cases

Renderer defaults: confirm_min15, min_oa_frac15, margin5, guard1.222222,
require_run_proof1; fixed startup10min and max gap1h. New overrides for retired
startup_delay_min/minimum_active_coverage_pct are refused, not silently applied.
Unknown confirm_seconds/confirm_rows are refused; confirm_min is minutes.
Numeric range and finite-kind checks do not enforce frontend step increments,
so require_run_proof.49/.5/.51 are legitimate source branch tests. No optional
parameter_controls replacement is authorized for this oracle packet.

Literal missing SQL columns produce undefined_column42703; that is distinct
from a present allNULL column. Optional physical absence may be represented in
the source wide contract by allNULL values only when explicitly disclosed, never
an unreported SQL rewrite. Wrong physical placement/topology remains blocked.

Duplicate timestamps have NO total ordering in the source's separate ROWS/LEAD/
LAG windows. Even identical original duplicate rows acquire different startup
markers; later tied-row reorder can change whether a positive hold belongs to
an eligible row/streak. The duplicate control therefore freezes two manually
possible totals600/900 of1500, labelled source-order ambiguous and NOT a
deterministic golden vector. Unique timestamps are required for deterministic
future adoption; no arbitrary tie-breaker or expected result is invented here.
