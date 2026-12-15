# Supply temperature too low at full heating command

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

FC07 compares an independent trailing supply-air temperature mean with the current
own-AHU supply setpoint minus the SAT allowance. The temperature comparison is strict.
The current heating-coil valve command must also meet the inclusive full-command threshold.
Defaults are a300s SAT window,1K allowance,99% full command and1800s persistence.
There is no fan-heat correction, fan-speed allowance or valve-error subtraction in this rule.

## Current command and setpoint, processed SAT

SAT alone has a declared window. The setpoint and heating command are current observations;
neither is averaged. A setpoint reset can therefore change the comparison immediately while
SAT still represents its trailing history. The staged logic graph and symbols make those
choices explicit. Current required SAT remains necessary even if a historical mean is known.

Command99% and100% pass the default threshold; valid98.5% does not. A valid command below
the threshold makes this specific fault predicate healthy false and remains covered.
A nonfinite or out-of-range command is different: the separate input eligibility expression
fails or is unknown, yielding unknown raw/confirmed and uncovered active time. That failure
clears confirmation but preserves the SAT bank and fan activation. Commissioning cannot
bypass command validity. The0..100 command domain is published; these assessment and
history choices are explicit OBA semantics, not extra claims about the guideline.

No command clamping, inferred0..1 normalization or feedback fallback is performed. A value
of0.99 is0.99% in the canonical API; a fractional controller source needs explicit boundary
conversion. The command threshold parameter is bounded0..100 as an OBA validation choice.

## Binding and equipment scope

Use exact pinned `discharge_air_temperature` and `discharge_air_temperature_setpoint`
for this AHU, not propagated terminal temperatures, zone setpoints or a historical setpoint.
Use exact `heating_valve_position_command`: despite the word position, it is the commanded
opening, not measured feedback. Bind the AHU's own heating-coil valve, never terminal reheat,
a general heating enable, or a gas/electric output under an invented alias.

The pinned upstream command role lists a possible feedback fallback. This draft deliberately
does not activate it. A supplied feedback measurement can be useful during investigation,
but it is not substituted into this equation. The pinned role's S223 grounding is preserved;
its Haystack heat/valve/cmd markers require explicit equipment scope. No exact whole-role
Brick heating-valve command class is claimed: generic Valve_Position_Command alone does
not establish heating equipment and scope. The SAT setpoint has a pinned exact Brick witness.

Omit FC07 when a heating coil is structurally absent, as the public row directs. A missing
command does not establish absence. This draft covers the hydronic valve binding; alternative
heating-output bindings require their own source and configuration decision. Supplied state1
comes through the explicit classifier/topology boundary and is never inferred by this kernel.
The evaluator does not silently reclassify contradictory supplied demonstration data.

## Source and variant crosswalk

Public Addendum u §5.16.14.5 defines SAT, SATSP and HC; .6(a) defines independent means;
Table.7 gives default allowances/delays; Table.8 FC7 gives the inequality, state1 and
heating-coil omission. Controls follow .11(b), .14 and .15. Addendum p physical PDFpage12
(printed10) clearly corroborates the strict temperature comparison and inclusive99% command.
The explanatory prose here is original; no licensed table or clause text is reproduced.

Pinned Open-FDD commit16b34032255f76fc4ff527c094c1b63f6f7085bd notebook FC7, cookbook
fc7, native SQL fc7_sat_low_heating.sql and registry FC7 are a named variant. They use
current SAT, a0.638888889K SAT allowance,90% full command and600s confirmation. The
cookbook normalizes percent commands to fractions internally; that is not this canonical
API's input rule. The variant contains no fan-heat or valve-error subtraction either.
No existing native output supplied these hand expectations. LBNL operator context is not
an FC07 predicate or coil-binding oracle.

## Temporal controls

Fan proof, bounded gaps, optional startup holdoff, latest served-group mode suppression,
continuous-true persistence and bounded commissioning use the shared pipeline. Missing
current setpoint/command or invalid command never clears a valid SAT history. A known
unsupported state excludes its interval from active assessment while retaining history;
unknown state remains active but uncovered. Both clear confirmation. Fan off/unknown and
oversized gaps reset the bank and startup activation. Valid subthreshold command is healthy
and also breaks a true confirmation streak.

Synthetic events are limited to known test start/expiry and mode-expiry strictly inside
eligible original intervals. Ordinary confirmation and startup deadlines do not invent
samples. Expanded intervals drive summary duration; output series retain original rows.
Future mode evidence is normalized missing at its original observation and cannot become
valid just because a later synthetic event advances time. Commissioning bypasses only
mode suppression and persistence, not proof, state, current validity, windows or startup.

## Worked hand derivation

The `fault` case selects zero SAT smoothing to isolate confirmation. SAT10°C is below
SP20°C minus1K, or19°C, and command100% meets99%. At0/60/120/180s raw is true.
With120s persistence, confirmed is false/false/true/true. Active and covered duration are
180s; only120..180 contributes60fault seconds. The final sample has no forward duration.

The `sat-mean-not-current` case holds SAT10°C until300s, when the current observation
changes to20°C. The past300s mean is still10°C, so raw is true despite current20°C;
at360s the mean is12°C and remains below19°C. Conversely, `current-setpoint-not-mean`
changes the current setpoint to10°C at300s: mean SAT10°C is not below9°C, immediately
healthy. `current-command-not-mean` similarly uses current98% rather than a historical100%.

## Pre-native vector scope

All76 cases were authored as literal inputs, arrays and hand interval totals before native
FC07 code. They cover all seven required kinds, strict/inclusive boundaries, missing current
roles, percent-domain validity, nonzero confirmation reset after invalid or valid-low command,
current/mean discrimination, retained banks, proof/state/gap policies, coverage floors,
default7200s test expiry and commissioning nonbypass. No native or AST evaluator generated
expected output. Structural validation and independent peer review remain distinct from
runtime conformance. This isolated card is draft with all native implementations absent.

## Investigation

Verify SAT calibration, own-AHU setpoint and commanded-opening provenance first. Compare
feedback as a separate observation, then inspect heating-medium availability, delivery and
unwanted cooling. Verify supplied state/topology and commissioned delay/window settings.
This screening fault alone does not prove a stuck valve, poor coil sizing or an energy total.

## Sample-by-sample worked vector

This table transcribes the frozen, independently authored `fault` vector; it is not
output generated by an evaluator. The governing arithmetic and timing are derived above.
All source observations and overrides remain downloadable with the vector.

Parameter overrides: `{"confirmationSeconds": 120, "supplyAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | discharge_air_temperature=10; discharge_air_temperature_setpoint=20; heating_valve_position_command=100; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | discharge_air_temperature=10; discharge_air_temperature_setpoint=20; heating_valve_position_command=100; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | discharge_air_temperature=10; discharge_air_temperature_setpoint=20; heating_valve_position_command=100; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | discharge_air_temperature=10; discharge_air_temperature_setpoint=20; heating_valve_position_command=100; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
