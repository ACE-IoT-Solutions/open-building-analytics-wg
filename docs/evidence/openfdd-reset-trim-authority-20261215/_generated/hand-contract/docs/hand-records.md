# Original literal hand records

Read contract.md first. No executable expansion, evaluator or SQL query produced
these tables. A compact row is the literal history tuple (t,o,s,c,x,y): elapsed
seconds since 2026-12-15T00:00:00Z, operating_status, fan status, fan command, then
RESET SAT-setpoint/OAT or TRIM measured-pressure/request-count. N is SQL NULL.
Each case uses its own equipment_id equal to its case ID unless specified.
Unused columns in input_contract are NULL. All cases are separate input relations;
tables cannot be concatenated into one equipment history. All summaries below are
(fault_hours,covered_hours,active_hours,fault_pct), exact mathematical values.
Arrays follow input-row order; H=held_seconds, G=gap_after, A=proof_active,
R=raw_fault, E=streak_elapsed, C=confirmed. Final E can retain previous total.

Fixed hand profile R: RESET overrides reset_oat_ref20, reset_sat_at_ref12,
reset_slope25, reset_err1. Thus OAT20 predicts12; OAT24 predicts13. Profile T:
TRIM overrides duct_hi300, request_lo.75. Default confirmation R900s/T1800s;
all other controls retain defaults. Explicit timer0/900 overrides below mean
confirm_min0/15, not unsupported confirm_seconds overrides.

## Seven minimum kinds: RESET

R-fault [fault], profile R:
(0,1,1,N,14,20); (900,1,1,N,14,20); (1800,1,1,N,14,20).
H=[900,900,0], G=[0,0,0], A=[1,1,1], R=[1,1,1], E=[900,1800,1800],
C=[1,1,1]. Residual2>1; current first900 meets timer. Summary=(1/2,1/2,1/2,100).

R-healthy [healthy], profile R:
(0,1,1,N,13,24); (900,1,1,N,13,24); (1800,1,1,N,13,24).
H=[900,900,0], G=[0,0,0], A=[1,1,1], R=[0,0,0], E=[900,1800,1800],
C=[0,0,0]. Positive slope gives12+.25*4=13; summary=(0,1/2,1/2,0).

R-boundary [boundary], profile R, timer0:
(0,1,1,N,12.5,20); (900,1,1,N,13,20); (1800,1,1,N,13.5,20);
(2700,1,1,N,11.5,20); (3600,1,1,N,11,20); (4500,1,1,N,10.5,20);
(5400,1,1,N,12,20).
H=[900,900,900,900,900,900,0], G=all0, A=all1,
R=[0,0,1,0,0,1,0], E=[900,1800,900,900,1800,900,0], C=R.
Both signed comparator triplets and zero residual. Summary=(1/2,3/2,3/2,100/3).

R-missing [missing], profile R, timer0:
(0,1,1,N,N,20); (900,1,1,N,14,N); (1800,1,1,N,14,20).
H=[900,900,0], G=[0,0,0], A=[1,1,1], R=[0,0,1], E=[900,1800,0],
C=[0,0,1]. Each missing temperature gives false but covered/active. Final fault
has zero hold. Summary=(0,1/2,1/2,0).

R-gap [gap], profile R:
(0,1,1,N,14,20); (3600,1,1,N,14,20); (7201,1,1,N,14,20);
(8101,1,1,N,14,20).
H=[3600,0,900,0], G=[0,1,0,0], A=all1, R=all1,
E=[3600,3600,900,900], C=all1. Exactly3600 counts,3601 does not; next streak
restarts900. Summary=(5/4,5/4,5/4,100).

R-irregular [irregular], profile R:
(0,1,1,N,14,20); (450,1,1,N,14,20); (900,1,1,N,14,20);
(1800,1,1,N,14,20).
H=[450,450,900,0], G=all0, A=all1, R=all1,
E=[450,900,1800,1800], C=[0,1,1,1]. Half-timer first row is unconfirmed; entire
crossing row450 counts. Summary=(3/8,1/2,1/2,75).

R-gate-off [gate-off], profile R:
(0,0,1,N,14,20); (900,0,1,N,14,20); (1800,0,1,N,14,20).
H=[900,900,0], G=all0, A=all0, R=all0, E=[900,1800,1800], C=all0.
Known operating-off prevents global skip (COUNT nonzero). Summary=(0,1/2,0,0).

## Seven minimum kinds: TRIM

T-fault [fault], profile T:
(0,1,1,N,301,.75); (1800,1,1,N,301,.75); (3600,1,1,N,301,.75).
H=[1800,1800,0], G=all0, A=all1, R=all1, E=[1800,3600,3600], C=all1.
Pressure301>300 and requests.75<=.75. Summary=(1,1,1,100).

T-healthy [healthy], profile T:
(0,1,1,N,300,.75); (1800,1,1,N,300,.75); (3600,1,1,N,300,.75).
H=[1800,1800,0], G=all0, A=all1, R=all0, E=[1800,3600,3600], C=all0.
Equality pressure is healthy raw. Summary=(0,1,1,0).

T-boundary [boundary], profile T, timer0:
(0,1,1,N,299,.5); (900,1,1,N,299,.75); (1800,1,1,N,299,1);
(2700,1,1,N,300,.5); (3600,1,1,N,300,.75); (4500,1,1,N,300,1);
(5400,1,1,N,301,.5); (6300,1,1,N,301,.75); (7200,1,1,N,301,1);
(8100,1,1,N,301,1).
H=[900,900,900,900,900,900,900,900,900,0], G=all0, A=all1,
R=[0,0,0,0,0,0,1,1,0,0], E=[900,1800,2700,3600,4500,5400,900,1800,900,900],
C=R. Full crossed triplets with fractional count. Summary=(1/2,9/4,9/4,200/9).

T-missing [missing], profile T, timer0:
(0,1,1,N,N,.5); (900,1,1,N,301,N); (1800,1,1,N,301,.5).
H=[900,900,0], G=all0, A=all1, R=[0,0,1], E=[900,1800,0], C=[0,0,1].
NULL request is not zero. Summary=(0,1/2,1/2,0).

T-gap [gap], profile T:
(0,1,1,N,301,.5); (3600,1,1,N,301,.5); (7201,1,1,N,301,.5);
(8101,1,1,N,301,.5).
H=[3600,0,900,0], G=[0,1,0,0], A=all1, R=all1,
E=[3600,3600,900,900], C=[1,1,0,0]. Confirmation reset matters: only first hour
counts. Summary=(1,5/4,5/4,80).

T-irregular [irregular], profile T:
(0,1,1,N,301,.5); (900,1,1,N,301,.5); (1800,1,1,N,301,.5);
(3600,1,1,N,301,.5).
H=[900,900,1800,0], G=all0, A=all1, R=all1,
E=[900,1800,3600,3600], C=[0,1,1,1]. Summary=(3/4,1,1,75).

T-gate-off [gate-off], profile T:
(0,0,1,N,301,.5); (1800,0,1,N,301,.5); (3600,0,1,N,301,.5).
H=[1800,1800,0], G=all0, A=all0, R=all0, E=[1800,3600,3600], C=all0.
Summary=(0,1,0,0), not skipped.

## Additional literal paired histories

Each pair below supplies two independent literal histories, never a rule-derived
translation. R uses profile R; T uses profile T; timer0 throughout this section.

R-fan-fallback: (0,1,0,1,14,20); (900,1,N,1,14,20);
(1800,1,1,0,14,20); (2700,1,N,N,14,20); (3600,1,1,N,14,20).
T-fan-fallback: (0,1,0,1,301,.5); (900,1,N,1,301,.5);
(1800,1,1,0,301,.5); (2700,1,N,N,301,.5); (3600,1,1,N,301,.5).
Both H=[900,900,900,900,0], G=all0. R A=[1,1,1,0,1], R/C=[0,1,1,0,1],
E=[900,900,1800,900,0], summary=(1/2,1,3/4,200/3).
T A=all1, R/C=[0,1,1,1,1], E=[900,900,1800,2700,2700], summary=(3/4,1,1,75).
Status beats conflicting command, per-row command fallback, unknown current fan,
stopped-fan denominator and whole-column pandas distinction are all visible.

R-no-fans: (0,1,N,N,14,20); (900,1,N,N,14,20).
T-no-fans: (0,1,N,N,301,.5); (900,1,N,N,301,.5).
Both H=[900,0], G=[0,0]. R A=[0,0], R/C=[0,0], E=[900,900],
global skip1, summary=(NULL,0,0,NULL). T A=[1,1], R/C=[1,1], E=[900,900],
no skip, summary=(1/4,1/4,1/4,100). RESET still skips if gate disabled.

R-fan-elsewhere: (0,1,N,N,14,20); (900,1,1,N,14,20).
T-fan-elsewhere: (0,1,N,N,301,.5); (900,1,1,N,301,.5).
H=[900,0], G=[0,0]. R A=[0,1], R/C=[0,1], E=[900,0], no global skip,
summary=(0,1/4,0,0). T A=[1,1], R/C=[1,1], E=[900,900], summary=(1/4,1/4,1/4,100).
A final-only fan sample removes RESET global skip without adding active hold.

R-no-proof: (0,N,1,N,14,20); (900,N,1,N,14,20).
T-no-proof: (0,N,1,N,301,.5); (900,N,1,N,301,.5).
Both H=[900,0], G=[0,0], A/R/C=[0,0], E=[900,900], global skip1,
summary=(NULL,0,0,NULL). Covered is overridden, not merely elapsed zero.

R-disabled: (0,N,1,N,14,20); (900,N,1,N,14,20).
T-disabled: (0,N,1,N,301,.5); (900,N,1,N,301,.5).
Override proof0. Both H=[900,0], G=[0,0], A/R/C=[1,1], E=[900,900], no skip,
summary=(1/4,1/4,1/4,100). Same exact outcome for proof.49999999999999994;
proof.5 instead gives R-no-proof/T-no-proof outcomes. These are separate admitted
control records sharing identical literal history, not threshold rounding guesses.

R-proof-boundary: (0,N,1,N,14,20); (900,0,1,N,14,20);
(1800,.05,1,N,14,20); (2700,.0625,1,N,14,20); (3600,1,1,N,14,20).
T-proof-boundary: (0,N,1,N,301,.5); (900,0,1,N,301,.5);
(1800,.05,1,N,301,.5); (2700,.0625,1,N,301,.5); (3600,1,1,N,301,.5).
Both H=[900,900,900,900,0], G=all0, A/R/C=[0,0,0,1,1],
E=[900,1800,2700,900,900], summary=(1/4,1,1/4,100). Missing/off/.05 proof
contributes covered, not active; some non-NULL proof prevents global skip.

R-fan-boundary: (0,1,.03125,N,14,20); (900,1,.05,N,14,20);
(1800,1,.0625,N,14,20); (2700,1,.0625,N,14,20).
T-fan-boundary: (0,1,.03125,N,301,.5); (900,1,.05,N,301,.5);
(1800,1,.0625,N,301,.5); (2700,1,.0625,N,301,.5).
Both H=[900,900,900,0], G=all0, A=all1, R/C=[0,0,1,1],
E=[900,1800,900,900], summary=(1/4,3/4,3/4,100/3). Fan equality is stopped.

## Confirmation, integration, isolation and binding discriminators

R-crossing [irregular], profile R default timer:
(0,1,1,N,14,20); (600,1,1,N,14,20); (1200,1,1,N,14,20).
H=[600,600,0], G=all0, A/R=all1, E=[600,1200,1200], C=[0,1,1].
Timer crosses300s into second held row, yet full600 counts: summary=(1/6,1/3,1/3,50),
not 1/12 fault hours. Earlier600 never backfills.

T-crossing [irregular], profile T default timer:
(0,1,1,N,301,.5); (1200,1,1,N,301,.5); (2400,1,1,N,301,.5).
H=[1200,1200,0], G=all0, A/R=all1, E=[1200,2400,2400], C=[0,1,1].
Full1200 counts: summary=(1/3,2/3,2/3,50), not1/6 fault hours.

R-confirm-triplet [boundary], profile R, timer900:
(0,1,1,N,14,20); (899,1,1,N,14,20); (900,1,1,N,14,20);
(901,1,1,N,14,20).
H=[899,1,1,0], G=all0, A/R=all1, E=[899,900,901,901], C=[0,1,1,1].
Below/equal/above accumulated endpoints: summary=(1/1800,901/3600,901/3600,200/901).

T-confirm-triplet [boundary], profile T default timer1800:
(0,1,1,N,301,.5); (1799,1,1,N,301,.5); (1800,1,1,N,301,.5);
(1801,1,1,N,301,.5).
H=[1799,1,1,0], G=all0, A/R=all1, E=[1799,1800,1801,1801], C=[0,1,1,1].
Summary=(1/1800,1801/3600,1801/3600,200/1801).

R-transition [irregular], profile R default timer900:
(0,1,1,N,14,20); (450,1,1,N,12,20); (900,1,1,N,14,20);
(1350,1,1,N,14,20); (1800,1,1,N,14,20).
T-transition [irregular], profile T, override timer900:
(0,1,1,N,301,.5); (450,1,1,N,300,.5); (900,1,1,N,301,.5);
(1350,1,1,N,301,.5); (1800,1,1,N,301,.5).
Both H=[450,450,450,450,0], G=all0, A=all1, R=[1,0,1,1,1],
E=[450,450,450,900,900], C=[0,0,0,1,1]. First450 is not pooled across false
row. Summary=(1/8,1/2,1/2,25).

R-gap-short [gap], profile R default timer900:
(0,1,1,N,14,20); (3599,1,1,N,14,20).
T-gap-short [gap], profile T default timer1800:
(0,1,1,N,301,.5); (3599,1,1,N,301,.5).
Both H=[3599,0], G=[0,0], A/R/C=[1,1], E=[3599,3599],
summary=(3599/3600,3599/3600,3599/3600,100). Combined with gap cases this supplies
<,=,>3600 maximum-gap witnesses; no artificial cadence cap applies.

R-singleton [irregular], profile R timer0: (0,1,1,N,14,20).
T-singleton [irregular], profile T timer0: (0,1,1,N,301,.5).
Both H/G/E=[0], A/R/C=[1], summary=(0,0,0,0). Timer0 can confirm zero-held final
row but cannot invent elapsed time. Two empty-history records R-empty and T-empty
have no input rows and expected source output[], not a zero equipment summary.

R-defaults [fault], no control overrides:
(0,1,1,N,30,18.333333); (900,1,1,N,30,18.333333).
H=[900,0], G=[0,0], A/R/C=[1,1], E=[900,900], summary=(1/4,1/4,1/4,100).
The source prediction is safely near11.111111; decimal binary representation cannot
move residual near1.666667. This asserts a wide-margin comparison, not exact residual.
T-defaults [fault], no control overrides:
(0,1,1,N,400,0); (1800,1,1,N,400,0).
H=[1800,0], G=[0,0], A/R/C=[1,1], E=[1800,1800], summary=(1/2,1/2,1/2,100).

R-binding-sentinel [healthy], profile R timer0:
(0,1,1,N,13,24); (900,1,1,N,13,24).
Additional literal history columns: discharge_air_temperature=30,
weather_service_air_temperature=0 at both timestamps; all other unused fields NULL.
H=[900,0], A=[1,1], R/C=[0,0], E=[900,900], G=[0,0], summary=(0,1/4,1/4,0).
Measured SAT30 and weather0 cannot replace own setpoint13/intake24.
T-binding-sentinel [healthy], profile T timer0:
(0,1,1,N,299,.5); (900,1,1,N,299,.5).
Additional literal discharge_air_static_pressure_setpoint=600 both timestamps.
H=[900,0], A=[1,1], R/C=[0,0], E=[900,900], G=[0,0], summary=(0,1/4,1/4,0).
The high setpoint does not turn measured pressure299 into a fault.

R-isolation [fault], profile R timer0, rows carry explicit equipment prefix:
A:(0,1,1,N,14,20); B:(0,1,1,N,12,20);
A:(900,1,1,N,14,20); B:(1800,1,1,N,12,20).
A H=[900,0], A/R/C=[1,1], E=[900,900], G=[0,0], summary=(1/4,1/4,1/4,100).
B H=[1800,0], A=[1,1], R/C=[0,0], E=[1800,1800], G=[0,0], summary=(0,1/2,1/2,0).
T-isolation [fault], profile T timer0:
A:(0,1,1,N,301,.5); B:(0,1,1,N,299,.5);
A:(900,1,1,N,301,.5); B:(1800,1,1,N,299,.5).
Same literal H/A/R/E/C and summaries as R-isolation, two unordered output rows.
A's next timestamp is900, not B's same-time sample; no cross-equipment hold/streak.

## Independent basis and freeze status

All durations are literal differences of listed UTC offsets; sums and exact fractions
above were handwritten. RESET values use12+.25*(OAT-20), residual >1. TRIM uses
pressure>300 AND requests<=.75. The pinned SQL templates supply branch/hold/summary
semantics; source review supplies binding and variant interpretation. No implementation,
SQL execution, source example output or numeric golden generator was consulted.

This is a frozen original hand-record draft awaiting independent review. It contains
all seven minimum kinds per rule plus bounded fan/proof/NULL/denominator/confirmation/
gap/isolation/binding/renderer witnesses. Numeric text scale and percent-operation
order boundary remain explicitly open. No machine fixture, card, capability or native
candidate is admitted by this freeze. Any amendment must record old/new hashes and
its independent reason; later observed outputs cannot silently edit these expectations.
