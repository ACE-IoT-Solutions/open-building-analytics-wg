# Mixed-air temperature above its possible mixing range

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

Status: reviewed by independent agents within the documented scopes; current CI/matrix
verification is separate. Independent agent review of original source/content
and100 cases, plus peer review of the four additions, is recorded in the review receipt.
Python, Rust/compiled WASM and SQL on both declared engines passed all52 authored cases.
Four focused browser checks passed across the two pages; fresh canonical reports and full CI
remain separate. R, Axon and CDL remain not implemented.
Educational screening reference, not commissioned controls or a compliance determination.

## What it detects and why it matters

The averaged mixed-air reading is warmer than both adjusted source-air bounds. Check the three temperature measurements and their locations before treating this as a mechanical fault.

A misleading temperature signal can distort economizer and coil decisions and obscure other diagnostics. This screen identifies inconsistent measurement evidence; it does not identify a failed sensor or quantify energy savings.

The physical idea is a mixing envelope: ideal mixing cannot place bulk mixed-air temperature
arbitrarily beyond both source streams. Allowances make this a tolerant measurement-consistency
screen. A fault identifies inconsistent evidence, not which sensor or component caused it.

## Applicability, inputs and binding

Use on a running multi-zone VAV AHU with MAT, RAT and an explicitly selected outdoor reference.
Public Addendum u lists FC3 in all diagnostic states1–5. No operating_state, classifier, valve
or damper command is required, and this card has no operatingStateGate. Omit the condition when
MAT is unavailable rather than estimating it from the other temperatures.

| Required role | Unit | Meaning |
|---|---|---|
| mixed_air_temperature | °C | Bulk mixed-air measurement before the coils |
| return_air_temperature | °C | Return-air measurement appropriate to this AHU |
| outdoor_air_temperature_reference | °C | Explicit local-intake or documented shared reference |
| supply_fan_operating_status | 1 | Authoritative proof; running strictly above0.05 |
| zone_group_mode_last_changed_at | UTC Unix seconds | Latest actual change across all served groups |

There are no optional inputs. Blank/nonfinite current evidence is unknown, never healthy.
Known-off fan intervals are inactive; null status never falls back to a command. Future mode
claims are missing evidence and stay missing when copied into virtual control events.

The outdoor reference is an OBA extension, not a broadened Open-FDD local-intake role. For a local
sensor at the unit, explicitly bind that intake measurement and retain outdoorAirError=1K. For a
shared/global measured reference, record sensor identity, location, AHU association, timestamps
and representativeness, and explicitly set outdoorAirError=3K. No name/value-based source mode is
inferred. An unreviewed forecast is not a measured reference just because its units are Celsius.
Preserve upstream outdoor_air_intake_temperature's stricter own-AHU meaning in its separate variant.

Pinned Brick Outside_Air_Temperature_Sensor witnesses generic sensor meaning; it does not establish
the shared-to-AHU association. Pinned Haystack outside denotes an intake duct, so this broad shared
reference deliberately claims no exact Haystack profile. Binding provenance remains mandatory.

## Equation, symbols and strict boundaries

`\bar T_{ma}-\epsilon_{ma}>\max(\bar T_{ra}+\epsilon_{ra},\bar T_{oa}+\epsilon_{oa})`

Apply each sensor's own allowance BEFORE selecting the maximum of separately error-increased source readings. Do not select raw colder or
warmer air first, and do not move an error outside min/max. The inequality is strict; equality
is not a fault. Negative Celsius readings are valid, with kelvin differences on the same scale.

| Symbol | Meaning | Unit |
|---|---|---|
| \bar T_ma | Independent trailing mixed-air mean | °C |
| \bar T_ra | Independent trailing return-air mean | °C |
| \bar T_oa | Independent trailing outdoor-reference mean | °C |
| epsilon_ma | Mixed-air allowance | K |
| epsilon_ra | Return-air allowance | K |
| epsilon_oa | Explicit local/shared outdoor allowance | K |

Unequal-error worked counterexample: MAT27−3=24; RAT20+1=21 and OAT19+5=24 give maximum24, so24>24 is false. Raw-first would choose RAT20, compare24>21 and wrongly flag. This is literal arithmetic, not output generated
by a local or upstream implementation. The named vector pins this branch distinction.

## Parameters and processing

Defaults below have the cited witnesses. API ranges are original validation bounds, not
standard-prescribed commissioning ranges. Sensor calibration and actual placement still matter.

| Parameter | Default | API range | Unit | Default source |
|---|---:|---|---|---|
| `mixedAirError` | 3 | 0–20 | K | `g36-2018-u` |
| `returnAirError` | 1 | 0–20 | K | `g36-2018-u` |
| `outdoorAirError` | 1 | 0–20 | K | `g36-2018-u` |
| `mixedAirSmoothingSeconds` | 300 | 0–86400 | s | `g36-2018-u` |
| `returnAirSmoothingSeconds` | 300 | 0–86400 | s | `g36-2018-u` |
| `outdoorAirSmoothingSeconds` | 300 | 0–86400 | s | `g36-2018-u` |
| `confirmationSeconds` | 1800 | 0–86400 | s | `g36-2018-u` |
| `holdoffSeconds` | 0 | 0–86400 | s | `oba-original` |
| `maxGapSeconds` | 3600 | 1–86400 | s | `oba-original` |
| `coverageFloor` | 0 | 0–1 | 1 | `oba-original` |
| `modeDelaySeconds` | 1800 | 0–86400 | s | `g36-2018-u` |
| `testModeStartedAt` | -1 | -1–4102444800 | s | `oba-original` |
| `testModeDurationSeconds` | 7200 | 1–7200 | s | `g36-2018-u` |

Each independent temperature window defaults to300s; the source describes1-minute sampling.
With window0 use current input. Otherwise a full held-time window is required, excluding the
current zero-duration observation. Different configured windows intentionally compare different
histories. Independent windows do not imply a state binding.

Fan proof and startup timing precede measurement collection. Valid temperature histories continue
through missing nonsmoothed mode evidence. A missing temperature creates only that role's held-time
hole. At a row with current MAT null, a fully covered past mean can remain known diagnostically,
but required-current-input policy still makes raw unknown. Its forward interval creates the hole.
Fan-off/unknown proof and oversized gaps retain the shared reset behavior.

Mode suppression uses the latest REAL change across EVERY served zone group. Unknown history in
any group means unknown aggregate; first observation is not an invented change timestamp. Raw is
suppressed while now−changed<modeDelaySeconds; equality releases it. Valid means keep accumulating,
but confirmation clears. Separate startup holdoff defaults to0 and never restarts for AHU-state
changes. Source-backed mode suppression and alarm persistence both default to1800s.

Commissioning is active exactly on[start,start+duration), capped at7200s. It bypasses only mode
suppression and confirmation. It does not bypass fan proof, missing inputs, windows, startup
holdoff, gaps or coverage. Expiry restores ordinary delays using the unbroken true streak.
Known test start/expiry and valid mode-expiry events split eligible held intervals exactly. No
such event crosses an oversized original gap. Ordinary holdoff/confirmation deadlines alone do
not create observations. Original series and expanded duration timelines remain distinct.

## Worked fault example, sample by sample

All three windows are shortened to0 and confirmation to120s. Fan proof is1 and the group-mode
timestamp is historical0 throughout, so default mode suppression has already expired.
At every row: 40−3=37 > max(20+1,30+1)=31. Raw begins at0; confirmation first qualifies at120. Only120..180
counts as fault time:60s. Active and covered durations both equal180s; the final row holds no time.

| UTC timestamp | MAT °C | RAT °C | Outdoor °C | Raw | Confirmed |
|---|---:|---:|---:|---|---|
| 2026-01-01T00:00:00Z | 40 | 20 | 30 | true | false |
| 2026-01-01T00:01:00Z | 40 | 20 | 30 | true | false |
| 2026-01-01T00:02:00Z | 40 | 20 | 30 | true | true |
| 2026-01-01T00:03:00Z | 40 | 20 | 30 | true | true |

The separate default-timing vector keeps actual card defaults: means first exist at300s, then
1800s confirmation qualifies at2100s. By final timestamp2400s, active=2400, covered=2100 and
fault=300s. No earlier raw time becomes fault time retroactively.

## Diagrams

Per-rule equipment data highlights return air, the chosen outdoor reference, mixed air and fan
proof, with an original text alternative. MAT belongs in the mixing section before the coils.
Logic data is generated from the authored typed expression. Timing data is the fault vector's
literal raw/confirmed arrays. No ASHRAE artwork or source table is reproduced.
The common AHU renderer binds these temperature-role anchors from the scoped highlight data.
A rendered browser check and actual native outputs remain separate from authored figure data.

## Limits, false positives, causes and next checks

- Stratification and a single poorly located MAT probe can misrepresent the bulk mixed air.
- Wrong units, calibration, timestamps or point-to-AHU relationships can imitate a physical fault.
- A distant shared reference may be unrepresentative even with its explicit3K allowance.
- Different window lengths and rapid changes can temporarily compare mismatched histories.
- Local heat gain/loss or processes outside the assumed mixing model require engineering review.

1. Compare all three readings with independent calibrated measurements at their actual locations.
2. Inspect MAT averaging coverage across the mixing section and check stratification.
3. Check units, time alignment, calibration and each point's association with this AHU.
4. Confirm local/shared reference provenance and its explicit allowance before adjusting thresholds.
5. Investigate physical mixing and controls after establishing the measurement evidence.

Larger allowances reduce sensitivity. Longer confirmation rejects brief events but may hide
intermittency. This screen cannot identify the bad sensor, prove damper position or quantify savings.

## Variants and source-artifact discrepancy

[openfdd.fc3, pinned SQL](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/sql/fdd/postgres/rules/fc3_mat_high.sql)
is an external variant, not a delivered card. The pinned notebook rule_math_a.py renders raw-first
branch selection, but pinned SQL and cookbook_catalog.py choose between ERROR-ADJUSTED bounds.
Those artifacts disagree with unequal sensor errors. Counterexamples reject the notebook
interpretation; they are not blanket claims that Open-FDD native SQL/Pandas fails this predicate.
Exact source file paths, relevant lines and SHA256 values are in
[the draft review receipt](../../../docs/evidence/fc02-fc03-draft-review.json).

Other differences remain: this card uses three300s means and1800s confirmation; pinned upstream
uses current readings,600s confirmation and0.638888889K default errors for each sensor. Upstream
local intake and this explicit local/shared reference are related only through a documented binding.
No open-control-library equivalence has been reviewed or asserted.

## Provenance, implementation status and vector downloads

Public Addendum u §5.16.14.5–.6 supplies points/continuous averages; Table5.16.14.7 supplies SI
allowances and timing; Table5.16.14.8 FC3 supplies this comparison; §5.16.14.9(a–e) lists all-state
applicability; amended .11(b), .14 and .15 cover mode suppression, persistence and bounded tests.
This is a public-source draft, not an assertion of review against the full licensed guideline.
LBNL MovingAverage/TrueDelay are operator witnesses, not FC3 predicate oracles. Prose and fixtures
are original; source tables or clause text are not reproduced. Licence/pin records remain explicit.

All language tabs must state not implemented until actual native code passes current conformance.
Each of52cases under vectors/ contains input.csv, readable hand arithmetic in case.json, and
literal expected.json. All seven kinds, each required input missing, comparison/branch boundaries,
independent means/holes, irregular/gap edges, defaults, confirmation resets, mode/holdoff and sparse
test timing are covered. No implementation generated the expected values.
A dedicated attributed LBNL dataset illustration remains separately tracked; synthetic inputs are not
misrepresented as measured data. Agent source/arithmetic review and native verification remain separate; implementation gates are pending.

## LBNL illustration source-integrity limitation

The [single-duct AHU audit](../../../docs/evidence/lbnl-sdahu-source-integrity.md) and its
[machine-readable evidence](../../../docs/evidence/lbnl-sdahu-source-integrity.json) document
an unresolved scenario-identity issue in one published simulated dataset archive. The inspected
outdoor-bias files labelled−4°C and+4°C have identical downloaded bytes, so those labels do not
establish independently verified injected severity. This is a specific source-artifact finding,
not a judgment about all LBNL datasets. A C2 illustrative example remains pending reliable source
identity; none of these archive labels or samples is used as a conformance oracle here.
