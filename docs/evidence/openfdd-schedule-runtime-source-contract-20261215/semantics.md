# Source mathematics, timing and assessment

Locators are 1-based against source-manifest.json's exact original MIT bytes under the
inherited intake `upstream/`. Read whole templates, not only matched-line indexes.
Notation: t_i in seconds, d_i=t_(i+1)-t_i; h_i=d_i when 0<d_i<=3600, otherwise 0.
Last sample h_i=0. None of these SELECTs extends the last sample by pollSeconds.
All partitions are equipment-local. Requests do not splice equipment or sites.

For the three SCHED templates, streak changes when raw changes or the previous d_i>3600.
Let E_i be the current-inclusive sum of h in the streak. Confirmed_i means
raw_i AND E_i>=confirm_seconds. This credits the entire current forward interval when
it reaches the threshold; it does not trim the interval to time after the threshold.
False and unknown-to-false rows break a true streak. A >3600 gap contributes zero and
breaks the next streak; exactly 3600 is eligible. A zero-length final interval can have a
true confirmed bit but adds no hours. Source SQL has no separate commissioned alarm status.

## SCHED-1

`sched1_unoccupied_runtime.sql:10–101`; pandas cookbook `sched1:2119–2143`;
fan helper `fan_status_on:988–990`; renderer `render_rule.py:143–250`.
U means occupancy text, trimmed/lowercased, is one of unoccupied, unocc, off, false,
night, standby, setback, no; OR its try_double result is <=.05. Unrecognized non-null
strings count as occupied. A null occupancy or fan immediately sets raw=false.
Otherwise raw = (fan>.05) AND U AND
(zone_temperature IS NULL OR low<=zone_temperature<=high).
Temperature endpoints are inclusive. No zone column, all-null zone and one null zone row
all use the no-zone fallback at those rows. The output covers **all h**, even rows with
unknown occupancy/fan. This is time represented by valid samples, not sensor coverage.
Fault seconds = sum h where confirmed; covered seconds = sum h; pct=100*fault/covered
or null for zero denominator. Default confirm=1800 s, low=20.5555556 °C,
high=23.888889 °C. Parameter ranges and default sources are frozen in parameters/sched-1.json.

## SCHED-MOTOR-OFFHRS

`sched_motor_offhrs.sql:21–128`; cookbook `138–160`, ranked helper `113–135`.
Choose the first non-null proof **per row**, not the first truthy value:
fan status, pump status, chilled-water pump status, chiller status, compressor status;
then fan command, chilled-water pump command, condenser-water pump command, tower fan
command. Statuses and fan command are on >.05; the last three commands are on >.5.
A proven OFF higher-priority role wins over a lower-priority ON role.
No current/power or feeder proof appears in this rule. No proof gives unknown.

A_i = proof known AND occupancy non-null AND zone_satisfied_fraction non-null.
raw_i = A_i AND proof_on AND U AND
(zone_satisfied_fraction >= 100*zone_sat_fraction - 1e-9).
U has SCHED-1's label/numeric rule. Unknown strings count occupied and assessed.
The 1e-9 guard is percent units, not fractions. Default fraction=.5, confirm=1800 s.
Do not silently convert a supplied .5 satisfied share to 50: source input is percent.
Streak E uses physical h in the SQL before final masking; an unassessed row has raw=false,
so it cannot carry a true streak. Counted seconds=h*A; fault seconds=counted*confirmed.
Unknown rows reduce the denominator; all unknown gives fault_hours=0, covered_hours=0,
fault_pct=null. Occupied or proven OFF but known rows remain counted healthy time.
Derived zone satisfaction must identify band, included zones, missing-zone treatment,
AHU feeder relationship (or plant/site scope), timestamps and aggregation custody.
The absent commented SQL analytics path cannot supply these facts automatically.

## SCHED-247

`sched247_always_on.sql:19–140`; cookbook `_sched247:163–222`, helpers `91–135`.
Per-row proof priority: fan status, pump status, chilled-water pump status, chiller status,
compressor status, **chiller current**, tower fan command, fan command, chilled-water pump
command. Status/current on >.05 (even current uses .05 A here, not SC's 5 A).
Fan command >.05; other commands >.5. First non-null wins. Unknown remains unknown.

K_i=h_i if proof known else 0. ON=sum K*on, OFF=sum K*(not on),
W=last_timestamp-first_timestamp, UNKNOWN=max(W-ON-OFF,0).
Assessment is no_proof when ON+OFF<=0; insufficient_proof when
ON+OFF < .9*max(W,86400); assessed otherwise. Exactly 21.6h of proof can qualify in
an observed 21.6h window. This is a 24h lower bound on the completeness denominator,
not an unconditional requirement for a 24h observed window.
Qualify = assessed AND 100*ON/(ON+OFF)>=always_on_pct (default95).
raw_i=qualify AND proof_on_i. Confirmation default=3600 s; uses K in E.
Fault seconds=sum K*confirmed. Covered=ON+OFF. For no/insufficient proof, fault hours
and pct are null; all duration components and assessment still return. Observed unknown
time includes gaps and unknown proof, never an assumed OFF. Pressure-inferred running
is a pandas diagnostic metric only and cannot make this SQL predicate true.

## SHORT-CYCLE

`short_cycle.sql:22–218`; cookbook wrapper `1875–1879`;
`short_cycle.py:20–133`; supplemental runtime_intervals.py pins 3600s elapsed cap.
This rule is procedural; do not replace it with simple rising-edge counting or max duty.

1. Per **whole equipment window**, form candidate arrays in priority order boiler status,
   compressor status, chiller status, (chiller current>5 A), (chiller power>1 kW).
   Analog null remains null. Choose first candidate ever >.05; if none, first with any
   non-null value. No candidate -> no_run_status. Choosing by row is incorrect here.
2. Remove nulls of the chosen proof for cycle neighbors. For each valid proof v,
   u=clamp(v,0,1); class is off when v<=.05, full when v>=.95, partial otherwise.
   Gap>3600 between valid samples breaks a sequence. Cycle on-time holds to next
   **valid proof** if its delta is positive and <=3600. Thus a null row may be bridged
   for cycle construction, though that row contributes no final coverage.
3. A run is successive non-off valid samples, bounded by off or a large gap. A rise
   following observed off is a seen start; a run beginning at the window/gap is not.
   Within consecutive partial samples number k from zero; capture whether the partial
   chain begins a run. A partial closes an open cycle at odd k when chain begins a run,
   even k otherwise. A run start or sample following a closing partial opens a cycle.
   Its start is counted if it follows an observed off, or reopens inside a run.
4. For each cycle sum u*valid-proof-held seconds. Its stop is seen when a partial closes
   it or next valid sample is off without a large gap. It is short only if start and
   stop are both seen AND summed on-time <min_on_seconds (default600).
   A short event is attached to the cycle's last non-off sample timestamp, not the next
   OFF timestamp. Endpoint incompleteness must not be invented away.
5. At each valid timestamp count start/short events whose epoch difference is <=3599.999s
   under the original SQL RANGE frame. raw=(starts>max_starts_per_hour) OR
   (shorts>=min_short_cycles), defaults6 and3. There is no extra confirmation.
   A valid proof interval >900s and <=3600s marks coarse; carry its maximum over the
   same RANGE. Exactly900 is fine; exactly3600 is coarse but not a gap.
6. Return to **all history rows** for final forward h. Missing chosen-proof rows have no
   judged record, counted=0. A coarse hour with raw=false is unknown, counted=0;
   coarse raw=true counts h and is lower-bound fault evidence. Other judged rows count h.
   Confirmed=raw (false for missing rows). A coarse fault marks coarse_floor only when
   its counted interval is positive. No coverage -> insufficient_trend, except absence
   of any proof has priority no_run_status. Otherwise assessment=coarse_floor if any
   counted coarse fault, assessed if none. Covered/fault/pct retain source final float8
   casts and null branches. No occupancy gate excludes observed OFF samples.

`parameters/short-cycle.json` keeps all three tuner ranges. Both count tuners accept
fractional values in source. Compare start count strictly `>`; short count `>=`;
short on-time strictly `<`. No generic global pipeline can alter these comparisons.
