# Open-FDD SQL variant: current thermal outdoor-air fraction mismatch

## Exact primary witness and equation

Original source commit16b34032255f76fc4ff527c094c1b63f6f7085bd:
`sql/fdd/postgres/rules/fc6_oa_frac_mismatch.sql`,
SHA256`03354867d6c629ef948aa80729bc405c9da27670f93f95d0cf5a2bebd35a3414`. The source-profile registry binds this exact
upstream ID`FC6`; aliases do not silently select another rule.
The original renderer/catalog and SI-to-wire contract are separately pinned.

abs(R-O)>=guard AND flow>0 AND required cells nonnull AND abs((M-R)/NULLIF(O-R,0)-design/flow)*100>error. Literal current ratio is unclamped. Source uses a tunable design-flow PARAMETER versus current summed terminal flow, not a measured AHU minimum-flow setpoint. Guard false, exact-zero denominator and invalid flow become CASE false.

All thermal observations are current provided values. There is no independently
smoothed temperature here and no supplied canonical operating_state. Command
conditions mean literal current source percentages, not measured position,
canonical topology/endpoints or a0..100 quality gate added by OBA. The diagram
presents the typed source expression but never executes it numerically.

## Source catalog parameters

| Canonical parameter | Default | Unit | Bounds | Original source key |
|---|---|---|---|---|
| confirmationSeconds | 600.0 | s | 0.0…3600.0 | confirm_min |
| outdoorAirFractionError | 15.0 | % | 5.0…100.0 | eps_airflow |
| designMinimumOutdoorAirFlow | 2.359735 | m³/s | 0.0…94.3894 | min_flow_design |
| minimumTemperatureSeparation | 2.777777778 | K | 0.0…16.666666667 | oat_rat_delta_min |
| requireRunProof | 1.0 | 1 | 0.0…1.0 | require_run_proof |
| pollSeconds | 300 | s | 1…86400 | poll_seconds argument |

Canonical SI is preserved. Delays divide by60 to original minutes; renderer
multiplies admitted minutes by60 for its effective CONFIRM_SECONDS literal.
Flow roles/parameters, where present, multiply canonicalm³/s by1000 to sourceL/s.
Both native and differential target must use the SAME admitted wire values and
explicit override keys. IEEE754 conversion rounding and strict-boundary effects
are part of this versioned profile; literal text/type route is retained.

Explicit legacy masters update only unsupplied corresponding child allowances.
Defaults alone do not trigger a master; an explicit child wins. Catalog defaults
are not a claim of universal sensor accuracy or a source-published physical
fan placement. Pinned source coil-port roles cannot be replaced automatically
by MAT/SAT or the broader canonical G36 reference-station extensions.

## Literal missingness, proof and retrospective time

Source coalesce-to-zero command roles for this rule: none.
Other missing raw conditions ultimately become SQL CASE false, not canonical
unknown assessment. Required columns are shape obligations; they are not a new
all-required-nonnull coverage gate. Own fan status takes precedence over its
start/stop command; if status is null, command supplies proof. Own on means
strictly>0.05. Resolved model operating_status is separate and required when
requireRunProof>=0.5. Disabling that control does not supply missing own proof.

The source requires the full two-row startup/mode count at declared300s cadence. The first row is blocked even with known-on fan.
Row guard widths use declared cadence, not elapsed sample spacing. An oversized
forward gap breaks confirmation but does not reset these source row banks.
There are no canonical group-mode/test timers or injected control events.

Original forward holds are positive and<=3600s, with no last-row tail. The source
true-streak SUM includes the current forward interval before confirmation.
This is a completed-history retrospective label, not an online alarm at the
first timestamp. Source running floor is5% of samples, not a held-time ratio.
Covered time does not establish sensor completeness and may exceed active time.
Global absent own/resolved proof preserves nullable source fault fields and
source_no_run_proof. Empty input has no grouped sourceSummary object.

## Worked input and independent output

The worked fault case uses offsets0/300/600/900s. See its raw CSV and explicit
case contract for every selected physical value. The source requires the full two-row startup/mode count at declared300s cadence. The first row is blocked even with known-on fan.
With default600s confirmation, the source oracle records raw
`[False, True, True, True]` and confirmed`[False, False, True, True]`. Its common SI counters
are fault300.0s, covered900.0s,
active900.0s. Exact original sourceSummary is
`{"faultHours":"0.08333333333333333333","coveredHours":"0.25000000000000000000","activeHours":"0.25000000000000000000","faultPercent":"33.3333333333333333"}`.
Those source NUMERIC decimal strings retain display scales; common counters
project exact source-suppressed held totals BEFORE hours division, never rounded
hours multiplied back. Timing figure links this actual input/output pair.

## Canonical and cookbook crosswalk

Canonical FC06 independently smooths R/O for quality eligibility and maps false eligibility to unknown; this source uses CURRENT R/O and false screening, full source mode row count.

The counterpart exists in pinned`open_fdd/rules/cookbook_catalog.py`,
function`fc6`, full-file SHA256
`5a227d0763844f7e403018115102c48bc5bd602a2876b85d00873e2790bc96dc`.
Null registry pandas_function does not establish absence of this function.
Direct cookbook execution is not the full runner's proof, alias normalization,
operational gate and confirmation. Percentage commands normalize to fractions
there, so compare equivalent physical values rather than equal raw numbers.
Cookbook EPS_TEMP_PARAM fallback0.638889 differs from SQL catalog0.638888889;
direct MIX_TOL/SUPPLY_TOL fallback0.6388888889 and fan0.3055555556 are separate
artifact defaults. SQL and NumPy RSS can differ by one binary64 ulp because
rendered integral/decimal literal overload routes differ. Default values do not
necessarily exhibit that difference; explicit numeric-route cases distinguish it.

## Pre-native authorship and acceptance boundary

This rule has28 individually authored input histories/manual raw
contracts. All seven kinds and each required null column are covered, plus
rule-specific strict/inclusive boundaries and current-vs-mean discrimination.
The inputs/contracts were frozen BEFORE original source-query execution.
Every manual raw prediction matches the exact pinned upstream renderer/template
on PostgreSQL17.12. Final arrays, counters and decimal strings are honestly
labeled ORACLE-derived, not entirely hand-derived. Projection-only query access
exposes original raw/confirmed/held fields; source predicates/window arithmetic
remain unchanged. No private production codec, new OBA fault kernel or numerical
AST generated these expectations.

All implementation capabilities remain not_implemented. Full15-card independent
pre-native review, failclosed API/error contracts, compatible runtime/portal
support and subsequent native/deployment gates remain necessary. Draft artifacts
are not completed teaching pages or universal Guideline36 compliance claims.

## FC6 counterpart difference

Pinned cookbook fc6 clips estimated outdoor fraction below0; primary SQL does not.
SQL explicitly requires nonnull fan COMMAND even if own status proves running,
and rejects total<=0 before division. Current R/O guard false and NULLIF exact-zero
denominator yield CASE false. There is no unsourced epsilon/clamp, flow-target
inference or substitution of actual-AHU flow for the summed terminal role.
