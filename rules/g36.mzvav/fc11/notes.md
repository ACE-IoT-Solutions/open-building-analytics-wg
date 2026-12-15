# Outdoor air too cold for the current mechanical-cooling target

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

FC11 asks whether independent OATmean plus its allowance is strictly below the current
own-AHU supply setpoint minus the positive fan rise minus the SAT allowance. Supplied state3
establishes applicability. Only OAT is measured/averaged here; no measured SAT or MAT column
is required. SAT allowance remains a sourced parameter without creating a physical input.
Defaults are300s OAT averaging, local OAT allowance1K, SAT allowance1K, fan rise1K and
continuous persistence1800s. Shared/global OAT3K requires explicit provenance.

## Strict boundary and correction direction

At SP20, fan1 and SATallowance1, RHS is18°C. OAT17 plus1 is18, healthy equality; OAT16.5
plus1 is17.5, a fault. Increasing the outdoor or SAT allowance reduces sensitivity. At OAT16,
local1 gives17<18 fault, but explicit shared3 gives19, healthy. A shared-reference allowance
is never selected automatically from the generic role name.

The positive fan rise is subtracted on the setpoint side under the published downstream-fan
control-temperature convention. Use0 only with documented fan outside the relevant outdoor-
to-controlled-temperature path. This can change a boundary, but no negative correction or
control/sensor position is inferred from numerical observations. No MAT measurement or
MAT-based structural omission belongs in this rule.

## Current setpoint versus processed outdoor evidence

OAT alone has an independent complete past window; current outdoor evidence still must
exist. The own-AHU effective setpoint is current, never averaged. An OAT10→20 change at300s
still has mean10 then12 at360: LHS11/13 remains below18 while current-OAT substitution would
be healthy. A current setpoint20→5 change at300 instead givesRHS3 immediately, healthy
against OATmean10+1; using a historic setpoint would wrongly retain the fault.

## Literal finite-side arithmetic

Preserve each published side separately: OATmean+allowance versus (currentSP−fan)−SATallowance.
Do not rewrite the comparison as a difference that could introduce overflow. The pre-native
finite-side examples use opposite±1e308 temperatures: each corrected side remains finite
under bounded small allowances, so the strict comparison is known true or false. No arbitrary
temperature clamp or artificial unavailable result is added.

## Bindings and structural scope

Bind representative outdoor evidence and the exact pinned own-AHU current supply/discharge
setpoint, never a zone/terminal or historical setpoint. No cooling/damper command input is
required because supplied state3 comes through the explicit topology/classifier boundary.
A missing required reference or setpoint is unknown evidence. Structural unavailability makes
this thermal path unbindable; it does not justify inventing SAT/MAT measurements or a fallback.

## Source and named variant crosswalk

Public Addendum u5.16.14.5/.6(a), Table.7 and Table.8 FC11 supply inputs, independently
adjustable means, operators, defaults, states and omission/placement context. Controls follow
.11(b), .14 and .15. Addendum p physicalPDFpage13/printed11 confirmsFC11, including strictless/state3.
Original teaching prose reproduces no licensed table or clause text.

Pinned OpenFDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook FC11, cookbook
fc11, nativeSQL `fc11_oa_sat_sp_clg.sql` and registry FC11 were independently inspected.
OpenFDD uses current OAT/currentSP, both errors0.638888889K, fan rise0.305555556K, cooling command>1%, outdoor damper>90% and600s persistence. Its sign/strict inequality agree, but mean/state/default choices differ.
None supplied expected outputs. LBNL MovingAverage/TrueDelay provides operator context,
not an FC11 predicate, uncertainty or placement oracle. Exact artifact hashes are recorded
in the isolated review receipt. Existing roles and ontology pins are reused unchanged.

## Temporal assessment and controls

Proof, supported state, complete independent means and current-required validity precede
assessment. Unknown state remains active but uncovered; known unsupported state excludes
its interval from active assessment. Both clear confirmation while retaining measurement
histories. Missing nonsmoothed evidence also preserves histories. Fan off/unknown and
oversized gaps reset banks and startup activation. Healthy raw false breaks a true streak
while remaining covered; unknown cannot silently become healthy.

Only known test start/expiry and mode expiry strictly inside eligible original forward
intervals create held-input control events. Ordinary startup or confirmation deadlines never
invent samples. Summaries integrate expanded intervals while series return original rows.
Future mode claims stay normalized missing through synthetic events until a fresh original
row supplies valid evidence. Commissioning overrides mode suppression and persistence only,
not proof/state/current validity/windows/startup or the literal source comparison.

## Worked hand timing

The `fault` case selects zero windows to isolate persistence and a constant true comparison.
At0/60/120/180s, raw is true; confirmation120s gives false/false/true/true. Active/covered
time is180s; only120..180 contributes60fault seconds. Final-point truth has no forward
duration. The no-overrides case separately exercises published300s windows/1800s persistence.

## Pre-native hand-vector scope

All71 literal cases were authored before any FC11 native code, including all seven
required kinds and the arithmetic edge cases described above. Inputs, raw/confirmed arrays
and interval totals were independently hand-derived, never supplied by native or AST
numerical evaluation. Typed analysis generates presentation only, and authored LaTeX
exactly matches that analysis. Structural validation, independent agent review and runtime
conformance are separate evidence. Card statusdraft/allnativeabsent awaits review and
separate parent authorization; no shared metadata or native files are changed.

## Investigation

Verify calibration, placement, representative references and timestamps first. Confirm
actual topology and supplied state through the classifier boundary. Document applicable
uncertainty, fan correction where present, windows and delays. Inspect physical delivery
after input evidence is sound; the alarm alone does not identify a failed component,
prove compliance or quantify capacity/energy.

## Sample-by-sample worked vector

This table transcribes the frozen, independently authored `fault` vector; it is not
output generated by an evaluator. The governing arithmetic and timing are derived above.
All source observations and overrides remain downloadable with the vector.

Parameter overrides: `{"confirmationSeconds": 120, "outdoorAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | outdoor_air_temperature_reference=10; discharge_air_temperature_setpoint=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | outdoor_air_temperature_reference=10; discharge_air_temperature_setpoint=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | outdoor_air_temperature_reference=10; discharge_air_temperature_setpoint=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | outdoor_air_temperature_reference=10; discharge_air_temperature_setpoint=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
