# Outdoor-air fraction versus effective minimum

Current availability: this reviewed card has Python, Rust, SQL, R, Axon and CDL
implementations. Read the current corpus-bound conformance matrix for their verified
vector coverage and runtime limits. Any draft or native-absence statements in the
pre-native authoring account below describe that historical checkpoint. They do not
replace the current implementation entries or establish full-guideline verification.

This draft implements the thermal-estimation path of public FC6. It is an educational
screen, not a ventilation-compliance calculation or an automatically commissioned control.
The supplied diagnostic state must be1 or4. Bind that state through the explicit classifier
boundary for the real topology; do not infer it from the fraction or missing coil data.

## Two percentages from current observations

Current MAT, RAT and OAT estimate outdoor-air percentage as
100 × (MAT−RAT)/(OAT−RAT). The current effective minimum outdoor-air flow divided by
current actual AHU total flow, multiplied by100, gives the target percentage.
The absolute difference must be strictly greater than30 percentage points by default.
A30-point difference is healthy, in either direction.

RAT and OAT also have independent trailing held-time means, default300s each. These means
only establish whether their separation is at least6K. They must never replace current
RAT/OAT in the fraction. MAT has no smoothing window in this rule. Every required current
measurement must still be finite, even when its past mean remains known.

## Eligibility is distinct from healthy

The independent mean separation must be at least the configured threshold. The current
OAT−RAT denominator must be exactly nonzero, actual total flow strictly positive, and
active minimum flow nonnegative. The normalized current measurements must all exist.
The declared eligibility expression is a separate Boolean graph, not an AND branch that
could falsely turn unavailable evidence into a healthy result.

False or unknown eligibility gives unknown raw and confirmed output and clears confirmation.
It preserves independent measurement banks, fan activation, startup origin and active
running time for supported/unknown state. Consequently an ineligible interval is active
but uncovered. Commissioning cannot bypass this condition. These unknown/coverage choices
are explicit OBA policies; the published inequality alone does not prescribe them.

There is no arbitrary denominator epsilon and no fraction clamp. A finite negative estimate
or estimate above100% is retained and evaluated literally. A minimum flow larger than actual
total flow similarly produces a target above100%. These observations are reasons to inspect
measurement/binding quality, not permission to silently change the supplied values.
A zero active minimum is valid. Zero/negative actual flow or negative minimum is unavailable.

## Binding and structural scope

Bind MAT at the mixing box, RAT on the relevant return stream, and OAT to an outdoor
reference representative of the entering stream. Structural absence of MAT makes this
thermal path unavailable. A missing measurement never proves structural absence.
No coil sensor is required and no additional coil-presence exclusion is inferred.

The effective active minimum must include the controller's current reset/DCV/arbitration.
Do not bind fixed design ventilation, minimum damper position, or a lower limit on the
permitted range of another setpoint. The actual total must have explicit own-AHU station
provenance or a complete time-aligned aggregate of all served terminal flows; an omitted
terminal is not zero. Canonical flows are m³/s. Convert L/s at the input boundary, never
inside the predicate. A measured outdoor-flow station method is outside this draft: there
is no selector, inferred fallback or station-specific removal of the separation guard.

The two flow names are honest local OBA proposals, not upstream vocabulary members.
Their exact whole-role Brick classes remain null. Brick's generic Outside_Air_Flow_Setpoint
does not establish effective-minimum semantics; Min_Outside_Air_Flow_Setpoint_Limit means a
permitted lower bound and is not this role. A station actual-flow input can originate from
Supply_Air_Flow_Sensor with explicit own-AHU scope, while a derived terminal sum is not
asserted to be a physical sensor. Constituent Haystack markers do not prove either binding.

## Source and variant crosswalk

Public Addendum u §5.16.14.6(a/b/c), Tables5.16.14.7/.8 FC6 and controls .11(b)/.14/.15
supply equation/default/state context. Addendum p PDFpages9/12 corroborates the current
fractions, effective minimum, separation, strict mismatch and states. Original prose here
paraphrases source meaning; no ASHRAE table or clause text is copied.

Pinned Open-FDD notebook FC6 uses the same fraction structure but a fixed design minimum.
The registered variant has2.777777778K current separation,15-point mismatch, design
minimum2359.735L/s and600s confirmation. Its cookbook lower-clamps the estimated fraction;
its native SQL does not clamp and returns false for nonpositive flow. This draft uses
separate averaged eligibility, an active target,30 points and1800s confirmation, with the
explicit unknown/unclamped policies above. Neither existing artifact supplies these
expected outputs. LBNL Buildings provides independent operator context, not an FC6 oracle.

## Temporal stages

The same proven fan, bounded gaps, optional startup holdoff, group-mode suppression,
continuous-true confirmation and bounded commissioning controls apply. Supported1↔4
transitions preserve the raw-true streak. Unknown state clears confirmation but preserves
active time and temperature histories; known unsupported state excludes its interval
from active assessment while retaining histories. Proof false/unknown and oversized gaps
reset the banks. A missing current MAT/flow does not reset RAT/OAT histories.

Only known control events strictly inside an eligible original forward interval are expanded:
test start/expiry and mode-suppression expiry. Startup and ordinary confirmation deadlines
do not invent samples. Series return original rows; expanded intervals determine duration.
A future mode timestamp is normalized missing at the original observation and cannot become
valid merely because a synthetic event advances time. Test mode bypasses mode and persistence
only, never current validity, windows, startup, proof, state or eligibility.

## Worked hand example

The `fault` case uses current RAT20°C, OAT10°C, MAT14°C, active minimum0.2m³/s and actual
total1m³/s. Estimated percentage is100×(14−20)/(10−20)=60; target is20; mismatch40>30.
Zero windows are explicitly selected to isolate confirmation. At0/60/120/180s raw is
true throughout, but120s confirmation first passes at120. Active and covered time are180s;
only120..180 contributes60fault seconds. The final sample has no following duration.

## Independent hand-vector scope

All87 cases were authored as literal input/expected arrays and duration totals before a
native FC06 predicate. They include all seven required kinds, both strict-boundary directions,
current-versus-mean counterexamples, complete unequal windows and role-local holes,
current denominator zero despite valid means, retained banks during eligibility failure,
unclamped negative/over100 estimates and over100 targets, state continuity, proof/gap
resets, default7200s test expiry, nonbypass rules and coverage-floor precedence.
No native evaluator or AST evaluator generated expected output. Independent peer review
and structural validation are separate evidence; no runtime pass or implemented status is claimed.

## Investigation sequence

First inspect sensor calibration, stratification and timestamps. Then verify the outdoor
reference and flow provenance/units, effective current minimum, complete terminal coverage
and supplied state. Investigate actual outdoor-air delivery after that evidence is sound.
An alarm alone does not establish a stuck damper, a compliance violation or an energy total.

## Sample-by-sample worked vector

This table transcribes the frozen, independently authored `fault` vector; it is not
output generated by an evaluator. The governing arithmetic and timing are derived above.
All source observations and overrides remain downloadable with the vector.

Parameter overrides: `{"confirmationSeconds": 120, "outdoorAirSmoothingSeconds": 0, "returnAirSmoothingSeconds": 0}`.

| UTC timestamp | Observed inputs (canonical units) | Raw | Confirmed |
| --- | --- | --- | --- |
| 2026-01-01T00:00:00Z | mixed_air_temperature=14; return_air_temperature=20; outdoor_air_temperature_reference=10; active_minimum_outdoor_air_volume_flow_rate_setpoint=0.2; air_handling_unit_total_air_volume_flow_rate=1; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:01:00Z | mixed_air_temperature=14; return_air_temperature=20; outdoor_air_temperature_reference=10; active_minimum_outdoor_air_volume_flow_rate_setpoint=0.2; air_handling_unit_total_air_volume_flow_rate=1; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | false |
| 2026-01-01T00:02:00Z | mixed_air_temperature=14; return_air_temperature=20; outdoor_air_temperature_reference=10; active_minimum_outdoor_air_volume_flow_rate_setpoint=0.2; air_handling_unit_total_air_volume_flow_rate=1; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |
| 2026-01-01T00:03:00Z | mixed_air_temperature=14; return_air_temperature=20; outdoor_air_temperature_reference=10; active_minimum_outdoor_air_volume_flow_rate_setpoint=0.2; air_handling_unit_total_air_volume_flow_rate=1; operating_state=1; supply_fan_operating_status=1; zone_group_mode_last_changed_at=0 | true | true |

Frozen expected summary: `{"activeSeconds": 180, "coveredSeconds": 180, "faultSeconds": 60, "reason": null, "status": "fault"}`.
