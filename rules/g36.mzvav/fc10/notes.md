# Mixed and outdoor-air disagreement during full outdoor-air cooling

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

FC10 takes the absolute difference of independent MAT and OAT means and compares it
strictly with sqrt(MATallowance² + OATallowance²). Supplied diagnostic state3 establishes
applicability. No SAT measurement, setpoint or fan-rise correction belongs in this equation.
Default means are300s independently, MAT allowance3K, local OAT allowance1K and continuous
persistence1800s. A shared/global reference uses3K only with explicit applicability/provenance.

## Exact RSS and literal arithmetic

Equality with the RSS threshold is healthy on either residual side. The exact hand-boundary
cases override allowances to3K and4K, making RSS exactly5K. MAT25/OAT20 gives+5, healthy;
MAT15/OAT20 gives−5, also healthy. MAT26/OAT20 and14/OAT20 give magnitude6, fault.
A magnitude6 distinguishes RSS5 from incorrect allowance sum7; magnitude4.5 distinguishes
RSS5 from incorrect maximum allowance4. Published default3K/1K produces sqrt10; default
cases stay away from that irrational boundary rather than inventing approximate equality.

Literal MATmean−OATmean must remain finite. Opposite finite values±1e308 produce a residual
of magnitude about2e308, beyond representablef64. Both signs are unknown raw/confirmed,
not infinity faults or database exceptions. No input-magnitude clamp, clipping, reassociation
or forced healthy result is introduced. This numerical assessment policy is an explicit OBA
choice, not an extra IEEE rule attributed to the public guideline.

The two overflow fixtures were hand-authored before any FC10 native kernel, at0/60/120s
with zero windows and confirmation. Running state3 yields active120/covered0/fault0,
reasonno_coverage. A further case completes60s banks with opposite huge means at60,
then at90 retains equal30s huge/ordinary holds. Their means are approximately±5e307,
and the residual approximately1e308 is now finite: assessment recovers at90 rather than
waiting for a reset bank to rewarm120. Unknown arithmetic clears confirmation only;
measurement histories, fan activation and supported active time survive.

## Bindings and omission

Use mixing-box MAT and an outdoor reference representative of the entering stream. Omit
FC10 when MAT is structurally unavailable. A missing sample never proves structural absence.
There is no fan-rise parameter to infer or adjust and no cooling/damper measurement input:
the real topology and supplied state3 come through the explicit classifier/binding boundary.
The shared-reference3K allowance is a commissioning choice with documented representativeness,
not inferred from role name or observed magnitude.

## Independent histories

Each mean has its own window and current-required validity. A current null blocks raw even
if the past mean is known; its held hole affects only that role. Unequal windows and abrupt
current changes distinguish actual independent means from current values or a shared bank.
MAT27→20 at300s still has mean27 then25.6 at360, while OAT stays20; both residuals exceed
RSS5. Conversely OAT20→27 still has mean20 then21.4; substituting current values would
incorrectly make both comparisons healthy.

## Source and named variant crosswalk

Public Addendum u5.16.14.5/.6(a), Table.7 and Table.8 FC10 supply inputs, independently
adjustable means, operators, defaults, states and omission/placement context. Controls follow
.11(b), .14 and .15. Addendum p physicalPDFpage12/printed10 confirmsFC10, including theRSS/state3/MATomission.
Original teaching prose reproduces no licensed table or clause text.

Pinned OpenFDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook FC10, cookbook
fc10, nativeSQL `fc10_mat_oa_clg.sql` and registry FC10 were independently inspected.
OpenFDD uses current MAT/OAT, both errors0.638888889K, cooling command>1%, outdoor damper>90% and600s persistence. It agrees on strict RSS structure but not independent means or supplied-state binding.
None supplied expected outputs. LBNL MovingAverage/TrueDelay provides operator context,
not an FC10 predicate, uncertainty or placement oracle. Exact artifact hashes are recorded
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

All72 literal cases were authored before any FC10 native code, including all seven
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

Parameter overrides: `{"confirmationSeconds": 120, "mixedAirError": 3, "mixedAirSmoothingSeconds": 0, "outdoorAirError": 4, "outdoorAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | mixed_air_temperature=27; outdoor_air_temperature_reference=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | mixed_air_temperature=27; outdoor_air_temperature_reference=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | mixed_air_temperature=27; outdoor_air_temperature_reference=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | mixed_air_temperature=27; outdoor_air_temperature_reference=20; operating_state=3; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
