# Outdoor air too warm for the current free-cooling target

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

In supplied diagnostic state2, FC09 compares an independent outdoor-air mean minus its
allowance with the current supply setpoint minus the positive fan rise plus the SAT allowance.
The comparison is strict. Default outdoor averaging is300s, local outdoor allowance1K,
SAT allowance1K, fan rise1K and continuous-true persistence1800s.

## Only OAT is measured and averaged here

This rule requires a current outdoor reference, current own-AHU supply setpoint, supplied
state, fan proof and latest served-group mode timestamp. It requires no measured SAT or
MAT column. The SAT allowance remains a sourced parameter on the setpoint side; it does
not create a physical sensor input. Do not add SAT/MAT warmup, missingness or structural
omission rules that are absent from this equation.

OAT alone has a trailing window. The setpoint is current, never averaged. Current required
outdoor evidence must remain finite even when a past mean is known. A current setpoint
reset can therefore change the result immediately while OAT still reflects its history.
There is no6K separation guard, outdoor-fraction calculation or command threshold in FC09.
The supplied state2 comes through the explicit classifier/topology boundary; the kernel
never infers it from missing or numerical command values.

## Sensor/reference and control-location provenance

Bind the actual entering-air reference and record its applicability to this AHU. The public
local-intake default is1K. An explicitly shared/global reference uses the published3K choice;
the generic role name alone does not automatically select it. A shared sensor must still
represent this intake. Set the allowance as an explicit commissioning/binding choice,
not by magnitude inference or by silently reusing a different sensor's uncertainty.

Use exact pinned `discharge_air_temperature_setpoint` for the own-AHU current effective
supply/discharge target. Do not bind a terminal, zone or historical setpoint. Its exact
Brick setpoint class is witnessed; equipment scope is still required at the binding boundary.
The copied role register also contains the separately reviewed FC07 heating-command role,
but FC09 neither requires nor reads that role.

The published downstream-fan control-temperature convention produces a positive fan-rise
term subtracted on the setpoint side. This describes the outdoor-to-controlled-supply thermal
path even though no SAT measurement stream is required here. Use0K only with explicit
provenance that the fan is outside that relevant path. Do not infer a negative correction
or a sensor/control location from temperature values. There is no required MAT sensor and
no blanket heating/cooling-coil omission inferred from missing measurements.

If the required outdoor reference or current setpoint is structurally unavailable, this
thermal test cannot be bound. A missing sample remains unknown evidence and never proves
that equipment or a sensor is absent.

## Sources and named variant

Public Addendum u §5.16.14.5/.6(a), Table.7 and Table.8 FC9 establish the input meanings,
independent means, local/shared uncertainty, fan convention, strict inequality and state2.
Controls follow .11(b), .14 and .15. Addendum p physical PDFpage12 corroborates FC9, and
its placement footnote is on physical PDFpage11. This prose is original; no licensed table
or clause text is reproduced.

Pinned Open-FDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook FC9, cookbook
fc9, native SQL fc9_oa_sat_sp_econ.sql and registry FC9 retain the same inequality/sign
structure but use current OAT, command-based economizer/cooling gates, SAT/OAT allowances
0.638888889K, fan rise0.305555556K and600s confirmation. The source path here instead
uses a supplied state and independent OAT mean with the public defaults. That named variant
is not an expected-output oracle. LBNL operator context is not an FC09 predicate witness.

## Worked strict boundary and provenance examples

With current setpoint20°C, fan rise1K and SAT allowance1K, the right side is20°C.
Local OAT21°C minus1K also gives20°C: healthy equality. OAT21.5°C gives20.5°C, a fault.
For a local reference at22°C, the left side21°C exceeds20°C. The same22°C observation
with an explicitly shared-reference3K allowance gives19°C and is healthy. Those are
configuration/provenance differences, not an automatic change in sensor identity.

The `fault` case selects zero OAT smoothing to isolate timing. Outdoor24°C minus1K is
23°C, above the right side20°C. At0/60/120/180s raw is true. Confirmation120s yields
false/false/true/true; active and covered180s, fault60s from120..180. Final-point truth
has no following duration. The no-overrides case separately exercises300s/1800s defaults.

The mean/current counterexample changes current OAT from24°C to16°C at300s. The complete
past mean is still24°C at300, then22.4°C at360; both support faults, while substituting
current16°C would incorrectly report healthy. A different case raises the current setpoint
to30°C at300s, immediately making the comparison healthy despite historical setpoint20°C.

## History, confirmation and controls

Missing current setpoint and unknown/unsupported state preserve OAT history. Unknown state
retains active running time but cannot be covered; known unsupported state excludes its
interval from active assessment. Both clear confirmation. Missing current OAT creates its
own held-history hole; a known prior mean does not bypass current validity. Proof false/
unknown and oversized gaps reset the bank and startup origin.

The common startup, latest-group-mode, persistence and bounded commissioning controls apply.
Only known test start/expiry and mode expiry strictly inside eligible original intervals
create held-input control events; ordinary confirmation/startup deadlines do not invent
samples. Summaries use expanded intervals and series retain original rows. A future mode
claim remains normalized missing through synthetic events until a fresh original row.
Commissioning bypasses mode and persistence only; it cannot bypass proof/state/current
validity, OAT warmup or startup, or turn healthy equality into a fault.

## Independent pre-native hand-vector scope

All75 cases were authored as literal inputs, expected arrays and interval totals before
FC09 native code. They cover all seven required kinds, strict boundaries, the local/shared
allowance choice, positive fan sign/explicit0K placement, no measured SAT/MAT columns,
current-versus-mean distinctions, missing evidence, nonzero streak resets, bank retention,
gap/state/proof policies, coverage floors, default7200s test expiry and no-overrides defaults.
No native or AST evaluator generated expectations. Structural validation and independent
manual review remain separate from runtime conformance. Card statusdraft/allnativeabsent
await separate parent authorization.

## Investigation

Check outdoor-reference representativeness, calibration and the configured local/shared
allowance. Check current setpoint/reset provenance and control-temperature/fan locations.
Verify state2 against the real topology/commands. Investigate economizer availability or
unwanted heat after input evidence is sound. This screen alone does not identify a failed
damper, quantify cooling capacity or prove an energy total.

## Sample-by-sample worked vector

This table transcribes the frozen, independently authored `fault` vector; it is not
output generated by an evaluator. The governing arithmetic and timing are derived above.
All source observations and overrides remain downloadable with the vector.

Parameter overrides: `{"confirmationSeconds": 120, "outdoorAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | outdoor_air_temperature_reference=24; discharge_air_temperature_setpoint=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | outdoor_air_temperature_reference=24; discharge_air_temperature_setpoint=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | outdoor_air_temperature_reference=24; discharge_air_temperature_setpoint=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | outdoor_air_temperature_reference=24; discharge_air_temperature_setpoint=20; operating_state=2; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
