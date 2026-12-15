# Independent scalar and temporal basis for C5 review

These are hand derivations, not full golden arrays or outputs obtained by running
a kernel, graph, chart routine, statistical fitter or candidate codec. Baselines
below are explicitly original illustrative values, not commissioned field values
or purported NIST universal defaults. Source-policy choices remain unfrozen.

## Signed airflow and normalization

Choose measured flow0.28125m3/s, setpoint0.125m3/s, mean0 and sigma0.03125m3/s.
The error is0.15625m3/s and normalized z5. All these fractions are binary-exact.
Reversing measured/setpoint gives error−0.15625 and z−5. With k3, each constant
positive sample adds2 to upper S; each constant negative sample adds2 to lower
6964 magnitude T (or−2 to signed6994 T). A relative error divided by setpoint
would instead be1.25 and is not the published normalization.

At mean0/sigma0.03125, measured0.03125 and setpoint0 also give z1; the zero
setpoint is not a normalization denominator. Invalid sigma0 must be refused or
unavailable by typed policy, never turned into an infinite artificial alarm.

The6994 absolute-flow variant would take abs(error) before its own statistical
normalization. Negative signed error therefore does not imply a negative
absolute-flow chart. Separate baseline values are required for the different
random variables; sharing signed-error sigma by convenience is not justified.

## Strict threshold and recovery

Starting S0 with k3 and z5, three eligible observations give candidate S2,4,6.
With illustrative h5, the flags are false,false,true: equality would not alarm.
For z4 the sequence1,2,3,4,5,6 alarms only at the sixth sample. The same
reasoning holds for lower magnitude T with z−4; signed lower is−1 through−6.

With no alarm-reset, after S6 a z0 observation gives S3 and another gives S0.
With the6994event-reset variant, the crossing sample has pre-reset score6,
eventtrue and stored post-reset0. The next z5 starts at2. These are distinct
profiles and require separate diagnostics; a hidden reset cannot share the same
state trace as the6964 no-automatic-reset proposal.

Using the6994study h900/k3 and constant z5, sample450 reaches900 exactly,
and sample451 reaches902 and crosses. If sample1 is at t0 and cadence60s,
sample451 is at27000s,7.5h after sample1. If the first eligible sample phase is
different, wall-clock delay changes accordingly. At5min cadence h180 crosses
on sample91:90intervals×300s=27000s. This explains the named study's cadence
relationship without making h900 a universal time-duration parameter.

## Zone error sign and endpoints

For HSP18°C/CSP24°C and zone29°C, both reports give error5K. With original
mean0/sigma1K, z5. For zone16°C, printed6964 gives18−16=+2K;
6994 gives16−18=−2K. With mean0/sigma0.5K, these normalize to+4/−4 and build
opposite directional charts. This hand counterexample must precede any sign
policy/kernel; no choice is silently encoded here.

At zone21°C the interior-deadband error is0. At exactly18 or24°C, the strict
printed branches do not explicitly select an expression; the proposed continuous
extension gives0, and must be recorded as an OBA boundary resolution. Swapped
HSP24/CSP18 is not permission to add both outside errors and claim a valid zone.

## Reheat differential and reset

With entering20°C, discharge25°C, command0, original mean0/sigma1K and k3,
error5K gives z5 and adds2 to upper S per sample. After five such ticks S10.
On a commanded-heating tick the method equation's error0 yields z0 and stored
S7 if the recursion continues; the worked6964 reset interpretation yields S0.
This discriminates reset from merely supplying an error0. Missing command cannot
be silently treated as exact0, and0.5percent command is nonzero under the exact
source test even though a secondary library's below1percent arm gate would pass.

For a qualified upstream approximation with entering20/discharge20.5, error0.5K
can be normal fan/duct heat rather than a leak. A commissioned mean0.5/sigma0.25
makes z0. Forcing mean0 would make z2; pretending either baseline is universal
would erase the very commissioning choice the source requires.

## Occupancy, missingness and summary

Before occupancy, sums must be0 even if sensors show a large error. For an
occupancy transition at t0, the proposed warmup excludes[0,3600); with a valid
scheduled sample at3600 the first increment may occur there. An unknown onset
or a process restart needs the policy decision described in the proposal.
Masking the flag while leaving yesterday's nonzero sum violates the source's
explicit unoccupied reset.

A missing-flow tick must not become error0, and it must not destroy an unrelated
valid zone-error chart by a shared row-validity mask. Whether the affected flow
state clears, holds, or refuses the broken cadence is an explicit policy issue;
current OBAcusum clears on missing. No newly invented sample may be inserted
just to preserve an advertised60s clock.

An alarm event at the last input row can count as one event while having zero
future held duration. That is why neither reset-count totals nor peak charts
can be presented as measured physicalfault hours. These scalar examples need
fullsevenkind, state/cadence/missing/baseline/source-sign vectors after review.
