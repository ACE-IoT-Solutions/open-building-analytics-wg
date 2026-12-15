# Supply air too warm relative to mixed air during cooling

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

FC12 compares (independent SATmean−SATallowance)−positiveFanRise with independent MATmean
plus its allowance using INCLUSIVE greater-than-or-equal. Supported states are2,3 and4,
including free-cooling state2. Defaults are300s independent SAT/MAT windows, SATallowance1K,
MATallowance3K, fan rise1K and continuous persistence1800s.

## Inclusive equality and supported-state continuity

With MAT20, allowances1/3 and fan1, RHS is23°C. SAT25−1−1 is also23: equality is a FAULT,
not healthy. SAT24.5 gives22.5, healthy; SAT25.5 gives23.5, fault. The exact equality is
independently tested in states2,3 and4. No extra cooling-command or damper-endpoint condition
is introduced. Supported2→3→4 transitions with a continuously true comparison preserve
confirmation and fan activation; diagnostic state is distinct from zone-group mode changes.

The positive fan rise is subtracted on the SAT side before comparison. Use0 only with explicit
outside-MAT/SAT-pair provenance under the published placement convention. The correction is
never inferred or negated from temperature observations. With SAT24, defaultfan1 gives22<23,
healthy; explicit outside-pair0 gives23=23, fault. There is no root-sum-square in FC12.

## Keep literal corrected sides

Preserve (SATmean−SATallowance)−fanRise and MATmean+MATallowance separately. Rewriting as
SATmean−MATmean could invent overflow absent from the source arithmetic. Opposite finite
means±1e308 with bounded small allowances leave both corrected sides finite: direct>= is
known true in one direction and false in the other. These finite-side contrast cases were
hand-authored before native code. No clipping, arbitrary magnitude rejection or reassociation
is used. Unrepresentable actual literal intermediates remain unavailable under OBA policy.

## Bindings, independent histories and omission

Use own-AHU SAT and mixing-box MAT. Omit FC12 if MAT is structurally unavailable, as the
public row directs; a missing measurement does not establish absence. No OAT, setpoint,
cooling-valve command or damper input is required. Real component capabilities and supplied
state are explicit topology/classifier bindings, not inferred from missing data.

SAT and MAT means have independent configurable windows; current finite evidence is still
required for each. A hole belongs only to its role, and an unequal-window comparison waits
for both actual means. SAT30→20 at300 still has mean30 then28; compared with MATmean20,
LHS28/26 stays above23 despite healthy current-SAT substitution. MAT20→30 instead still has
mean20 then22; RHS23/25 stays below28, despite healthy current-MAT substitution.

## Source and named variant crosswalk

Public Addendum u5.16.14.5/.6(a), Table.7 and Table.8 FC12 supply inputs, independently
adjustable means, operators, defaults, states and omission/placement context. Controls follow
.11(b), .14 and .15. Addendum p physicalPDFpage13/printed11 confirmsFC12, including clear>= andstates2–4.
Original teaching prose reproduces no licensed table or clause text.

Pinned OpenFDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook FC12, cookbook
fc12, nativeSQL `fc12_sat_mat_clg.sql` and registry FC12 were independently inspected.
OpenFDD notebook, cookbook and native SQL all use STRICT> rather than public>=, current SAT/MAT, errors0.638888889K, fan rise0.305555556K, cooling command>1% and (outdoor damper<=5% or>90%), with600s persistence. This also excludes public state2; it is an explicit named variant, never the source-faithful equality/state oracle.
None supplied expected outputs. LBNL MovingAverage/TrueDelay provides operator context,
not an FC12 predicate, uncertainty or placement oracle. Exact artifact hashes are recorded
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

All70 literal cases were authored before any FC12 native code, including all seven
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

Parameter overrides: `{"confirmationSeconds": 120, "mixedAirSmoothingSeconds": 0, "supplyAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | discharge_air_temperature=30; mixed_air_temperature=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | discharge_air_temperature=30; mixed_air_temperature=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | discharge_air_temperature=30; mixed_air_temperature=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | discharge_air_temperature=30; mixed_air_temperature=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
