# VPACC operational policy proposal: oba-vpacc-6964-corrected-60s-v1

Pre-native contract for three planned cards: airflow, zone-temperature and
reheat-differential. No schema, live card, capability or implementation is added.
The immutable source intake f57db1ba remains the evidence basis. These are named
OBA operational resolutions and the explicitly credited6994 sign correction,
not a claim that every typed boundary is specified by the2003 reports.

## Source and error definitions

NISTIR6964 §4 governs the three signed error signals and CUSUM method. For
zone temperature below the heating setpoint, use Tzone−HSP as explicitly
corroborated by NISTIR6994 Eq5c. Retain the printed6964 HSP−Tzone expression
as a documented alternative, not an unacknowledged replacement. The6994
absolute-airflow channel and normal alarm-reset/event-count profile are outside
this initial three-card policy.

- Airflow x=own measured terminal flow−own active terminal flow setpoint.
- Zone x=Tzone−CSP above CSP; x=Tzone−HSP below HSP; otherwise0.
  Equality at either target returns0 by the explicit continuity resolution.
  Require HSP<=CSP; an inverted pair is unknown channel evidence.
- Reheat x=qualified downstream−upstream air temperature if command is exactly0.
  A finite current command in(0,100] clears x and both accumulators to0;
  after occupancy warmup its threshold result is false. This follows the6964
  worked-example reset, not normalization of x0 through a nonzero trained mean.
  Missing/text/Boolean/nonfinite/out-of-domain command is unknown and resets
  the channel; never infer exact closure or use a1percent tolerance.

Current numerical measurements must be finite; no relative-flow denominator,
physical clamp or silent substitute is introduced. A zero flow setpoint is valid.
Absolute temperatures use the existing canonical degreesCelsius; differences,
means of temperature errors and their standard deviations use K. Flow error and
its statistics use m3/s. A selected upstream-AHU approximation requires the
specifically serving path and explicit provenance; no nearest-sensor inference.

## Required statistical configuration

Each structurally available channel requires an explicit finite signed error mean mu, finite sigma>0,
finite kPlus/kMinus>=0, and finite hPlus/hMinus>0. Zero/negative mu is valid;
no sigma floor or fake production default is supplied. Configure a fixed hardware
identity, channel/error-definition identity, quantity and unit,60s sampling
cadence, and provenance identifying the commissioned training data/interval and
estimation method. All must agree with the assessed channel/equipment/cadence.
A dual-sided symmetric configuration may explicitly assign equal values; equality
is not inferred from an omitted side. No online fitting helper is included.

Toy baselines used in hand controls are expressly labeled educational fixtures.
They do not certify a real terminal and are not automatic fallback when calibration
is missing. Missing/malformed commissioning configuration is a typed admission
error before evaluation. A baseline/configuration change starts new evaluation
state; do not carry sums across units, cadence, equipment or trained distributions.
Invalid static configuration is distinct from a missing observation.

## State and strict thresholds

After an eligible observed error, z=(x−mu)/sigma,
S=max(0,Sprevious+z−kPlus), and T=min(0,Tprevious+z+kMinus).
Diagnostics identify T as the signed negative lower accumulator. The6964 lower
magnitude is−T; alarms are algebraically equivalent under that mapping.
Raw is S>hPlus OR T<−hMinus. Confirmed equals raw: there is no G36 delay,
mode/test stage or separate confirmation period. Equality does not alarm.
The current sample contributes before comparison. Both accumulators start at0.

There is NO automatic reset when an alarm crosses its limit. A large sum can
stay above the limit for many observations and decline gradually. Optional
crossing diagnostics indicate false-to-true directional threshold changes;
they do not reset evidence or become invented physical fault hours. Deliberate
reheat reset, occupancy reset, missing-channel reset and clock-gap reset remain
separate causes. Missing/unrepresentable error, normalized value or cumulative
arithmetic yields unknown and resets the affected channel, never clipped infinity.

## Occupancy and exact clock

Occupancy is an explicitly bound current truth value. The abstract controls use
already-resolved true/false/unknown, not a new public ingress schema. Any future
raw representation must declare its encoding; no truthy text, schedule inference,
AHU-fan status or equipment-command fallback is permitted.

This initial profile requires an explicitly supplied common60s grid anchored at
the first UTC observation. Clocks are finite and strictly increasing; duplicate,
backward and off-grid times refuse input. A multiple-step missing interval is a
gap with zero held duration; no interpolation, synthetic sample or CUSUM update
crosses it. At the destination, occupancy clock and all channel sums restart.
A60s interval can be counted; last row always contributes zero future duration.

The first known occupied row starts the occupancy clock, even if a real building
may already have been occupied before collection. No implicit prior history is
admitted. Occupancy must remain continuously known true for3600s before channel
evaluation. Exclude[onset,onset+3600); an observed row exactly at expiry can be
first eligible. Before expiry, sums are0, errors/z are not evaluated, and raw/
confirmed are unknown. There are no synthetic CUSUM updates at expiry.

Known unoccupied or unknown occupancy clears both sums and the occupancy clock.
Unknown occupancy is not a healthy/unoccupied label. The next known occupied
row starts a fresh hour. Missing channel data resets only that channel while a
valid occupancy clock continues; another valid channel is unaffected. Once warmup
has completed, a repaired channel can increment immediately on its next scheduled
observation, with no invented extra occupied hour.

## Reheat branch readiness and structural availability

Installed reheat requires explicit command and qualified temperature bindings.
Declared source columns must exist, but their cells may be missing. With a known
command>0 after warmup, x/S/T are0 and raw=confirmed=false without requiring
finite temperature cells on that reset branch. Diagnose this as commanded-open
reset/suppressed leak test; false means no CUSUM alarm, not a healthy-coil proof.
Command0 requires both finite current temperatures. Unknown command cannot choose
either branch and resets the channel. During occupancy warmup there is no channel
evaluation even if the heating command is known open.

No reheat hardware or no discharge sensor makes this channel structurally
unavailable; it does not disable unrelated qualified channels. The no-reheat
cold-zone adaptation in6994 is not silently added to this initial profile; zone
heating-capability qualification is a separate explicit configuration question. Airflow requires a pressure-
independent box's active flow target. Initial scope excludes inferred dual-duct
stream splitting and silently adapted pressure-dependent airflow. Binding identity,
units, missing columns and contradictory structural metadata are admission checks,
not numerical healthy/fault results. Validate explicit structural declarations
first: contradictions refuse configuration, while a legitimate omitted channel
returns structural_unavailable without requiring calibration for nonexistent
hardware. Required calibration is checked before rows for each available channel.

## Summary accounting and exact precedence

Use only eligible positive60s held intervals, assigned the previous row's state.
Active is known-occupied time, including its3600s warmup and channel gaps. Known
unoccupied and unknown occupancy add no active duration; unknown occupancy evidence
is still retained. A missing timestamp interval adds no duration of any kind.
Covered requires completed occupied warmup and known raw. Fault requires raw/
confirmed true. A known open-reheat reset after warmup is covered/false. A final
zero-duration row cannot overwrite prior positive-duration evidence. A last-row
instantaneous alarm can therefore coexist with zero held fault duration; retain
the raw/confirmed endpoint and crossing diagnostics rather than inventing future time.

Proposed summary order, for independent policy review:
1. Structurally unavailable channel =>not_applicable/structural_unavailable.
   Malformed binding/configuration has already refused admission.
2. Empty input =>not_assessed/no_data.
3. Positive fault duration =>fault/null reason.
4. Positive covered duration =>pass if covered/active>=coverageFloor, otherwise
   not_assessed/insufficient_coverage. Proposed explicit coverageFloor default0;
   it is an OBA reporting control, not a NIST statistical calibration.
5. With no coverage/fault, choose positive-interval unresolved evidence in order:
   unknown_occupancy, arithmetic_unavailable, missing_required_input,
   input_ineligible, occupied_warmup. Known raw is covered regardless of its sign.
6. Active>0 with no earlier reason =>not_assessed/no_coverage.
7. Active0 with known unoccupied positive intervals =>not_applicable/unoccupied;
   otherwise =>not_assessed/no_active_time. A single row and gap-only series do
   not manufacture occupied/unoccupied duration.

These are screening-condition held durations, not measured physical defect hours.
Directional crossing counts and peak sums are separate diagnostics. Positive
coverage can coexist with unknown-occupancy intervals, which remain in diagnostics;
coverage/active is explicitly a known-occupied denominator, not whole-file sensor
completeness. No learner data, quiz result handling or learning analytics are added.
