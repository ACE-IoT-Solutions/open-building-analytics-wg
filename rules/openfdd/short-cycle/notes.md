# Frequent starts or repeated short completed cycles

## 1. Plain description

A proven boiler, compressor or chiller shows frequent starts or repeated completed cycles with little duty-weighted on-time. A quiet coarse trend is unknown because observed counts are only lower bounds. Educational reference screening logic, not commissioned controls.

## 2. Why it matters

Frequent cycling can prompt checks of staging, load and control behavior. This screen alone does not diagnose wear or establish an acceptable rate. No numerical savings, wear rate or comfort improvement is claimed.

## 3. Applicability

Registry equipment kinds: boiler, chiller, heatpump, ahu. One equipment, explicit
site/tenant, cadence and binding witness are required. No global operational gate,
occupancy inference, feeder proof, weather substitution or startup holdoff is added.
OFF samples remain observations. Empty history is an adapter refusal. Card required roles
identify binding context; they do not introduce a source missing-column refusal.

## 4. Inputs and binding custody

This rule uses its selected own-equipment proof and duty signals. It does not use occupancy, zone temperature or zone satisfaction. The chiller power adapter applies only when that listed proof signal is supplied.

The following wire conventions describe the four-rule family; they apply only to roles
listed by this card. Exact source keys and adapters are in
[role-bindings](../../../docs/evidence/openfdd-schedule-runtime-metadata-20261215/role-bindings.json).
Absent columns materialize typed SQL NULL; absent and all-null provenance stays distinct.
Numeric duties are finite FLOAT8, not boolean ontology truth. Occupancy numbers materialize
as decimal text; supplied text survives until source trim/lower/try_double. No inferred
occupancy is permitted. Canonical chiller power W divides by exactly1000 to original kW;
preserve both byte witnesses. Literal source vectors remain kW and cannot be relabeled W.
Zone satisfaction is percent, not fraction; caller provenance must identify included zones,
band, missing-zone policy, feeder/plant scope and timestamps. No aggregation is provided.

## 5. Math and symbol table

\[
u_i=\min(1,\max(0,v_i)),\quad a_c=\sum_{i\in c}u_i\widetilde h_i,\quad S_c=[\mathrm{seenStart}_c\land\mathrm{seenStop}_c\land a_c<m],\quad R_i=(N_i>b)\lor(M_i\ge k)
\]

Card symbols bind this rule's source roles and tuners. The shared glossary below spans
all four rules; unused symbols do not introduce required inputs or extra tuners. The
expression above and this rule's parameter table select the applicable symbols:

| Symbol | Meaning | Unit |
|---|---|---|
| t_i, d_i | UTC instant, next-row delta | s |
| h_i | positive delta<=3600, otherwise0; final0 | s |
| O_i, U_i | chosen proof ON, explicit occupancy unoccupied | 1 |
| f_i, T_i | fan proof, zone temperature | 1, °C |
| L, H | comfort_low, comfort_high | °C |
| z_i, q | satisfied percent, zone_sat_fraction | %, 1 |
| A_i, K_i | assessed bit, known-proof held time | 1, s |
| W, p | observed last-first window, always_on_pct | s, % |
| v_i, u_i | chosen proof, clamped duty | 1 |
| a_c, m | duty-weighted cycle on-time, min_on_seconds | s |
| N_i, M_i | start and completed short events in SQL frame | count |
| b, k | max_starts_per_hour, min_short_cycles | count |
| R_i, C_i, E_i | raw, confirmed, inclusive streak | 1, 1, s |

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

The explanation follows original SQL authority. Original operation order and PostgreSQL types
remain normative: FLOAT8 input comparisons coexist with NUMERIC EXTRACT/elapsed sums and
decimal parameter literals. SHORT-CYCLE retains explicit final FLOAT8 casts. Preserve
_format_value literals (including20.5555556) and the NUMERIC/FLOAT8 promotion route; do not
reassociate, round to display precision, saturate arithmetic or map source errors to zero.

## 6. Diagrams

[Equipment](figures/equipment.mmd), [logic](figures/logic.mmd) and
[timing](figures/timing.mmd) mark own proof roles, processing and the literal worked history.
Timing derives from hand arithmetic. SHORT-CYCLE prefix0 means no confirmation stage,
not a zero-length event window.

## 7. Parameters

Defaults/ranges preserve literal registry digits from parameters/short-cycle.json in the pinned
source packet. Slider steps are display only; admitted numeric values are not quantized.
SHORT-CYCLE has no confirmation stage and rejects confirm_seconds; that control and
renderer confirm_min belong only to the three SCHED rules. pollSeconds>=1 is separate
provenance and never extends the last sample. No retired controls or extra tuner is admitted.

| Parameter | Default | Inclusive range | Unit |
|---|---:|---|---|
| max_starts_per_hour | 6.0 | 2.0..20.0 | count (starts in source window) |
| min_on_seconds | 600.0 | 60.0..1800.0 | s |
| min_short_cycles | 3.0 | 1.0..10.0 | count (completed short cycles) |

The registry label NUM denotes a dimensionless numeric control here. Both count
thresholds accept fractional values and compare directly with observed integer event
counts; neither is rounded to an integer.

## 8. Worked example

[Literal request](vectors/original28-fault/request.json),
[hand expected](vectors/original28-fault/expected.json),
[authority](vectors/original28-fault/authority.json).

| Elapsed t (s) | Physical hold (s) | Raw | Inclusive prefix (s) | Confirmed | Fault hold (s) |
|---:|---:|---|---:|---|---:|
| 0 | 300 | false | 0 | false | 0 |
| 300 | 300 | false | 0 | false | 0 |
| 600 | 300 | false | 0 | false | 0 |
| 900 | 300 | false | 0 | false | 0 |
| 1200 | 300 | false | 0 | false | 0 |
| 1500 | 300 | true | 0 | true | 300 |
| 1800 | 0 | true | 0 | true | 0 |

Three observed 300s cycles start/end at rows300,900,1500 (stop seen next OFF). At1500 short count3>=3. Only1500..1800 holds fault300s; covered1800s; pct100*300/1800=50/3.

Expected exact rational summary: {"fault_hours": "1/12", "covered_hours": "1/2", "fault_pct": "50/3", "assessment": "assessed"}.

## 9. False positives and limits

Continuous-service requirements, optimum start, manual overrides and incorrect bindings can
explain advisories. Review commissioned intent before tuning. For the three SCHED rules,
a longer confirmation changes
the screen; it is not an assurance of diagnosis. Current-inclusive confirmation credits the
whole interval crossing the threshold. A final true sample adds no hours. Zero coverage or
null assessment is not health. The following family comparisons do not add requirements
to this card: SCHED-247's proof lower bound is21.6h, not a mandatory24h
observed window. SHORT-CYCLE cannot reconstruct hidden cycles or missing endpoints; its
partial-chain alternation and duty clamp must not be replaced by rising-edge shortcuts.

## 10. Likely causes and next checks

- Inspect staging, deadbands, minimum runtime and equipment capacity relative to load.
- Verify duty resampling, chosen proof and trend cadence before adjusting controls.

## 11. Variants and differences

[SCHED-1](../sched-1/notes.md) uses fan/occupancy with an optional comfort band.
[MOTOR](../sched-motor-offhrs/notes.md) requires known satisfaction and own ranked proof.
[SCHED-247](../sched-247/notes.md) qualifies a whole observed window with sufficient proof.
[SHORT-CYCLE](../short-cycle/notes.md) picks one whole-window proof and counts observed duty
cycles without occupancy. These differ in predicate, missingness and denominators.

Pandas finalize_result rounds hours/percent and gives percent0 on zero denominator; SQL
retains unrounded nullable outputs. SCHED-1 cookbook low20.555556 differs from registry
20.5555556. SCHED-247 pressure/conflict diagnostics do not enter SQL. Its generic pandas
coverage and SHORT-CYCLE's unforwarded coverage attr differ from SELECT denominators.
SQL SHORT-CYCLE includes event age3599.999s; pandas rolling3600s is left-open at3600;
ages strictly between3599.999 and3600 differ. Registry MOTOR equipment kinds govern this
profile despite broader renderer kinds. See the full pinned source differences.md.

## 12. Provenance and licensing

Original Open-FDD upstream16b34032255f76fc4ff527c094c1b63f6f7085bd; locators: short_cycle.sql:22–218; cookbook:1875–1879; short_cycle.py:20–133; supplemental runtime_intervals.py.
Intake author e75c9d7b is not the upstream pin. Source-manifest.json pins exact bytes.
Contract and additive message-policy-v2/number-token-policy-v3 retain source execution errors.
Original PG qualification138d52c compares independent hand arithmetic to first-original
observations; it cannot authorize rewriting hand answers or claiming native admission.
Original MIT Open-FDD/PostgreSQL notices are preserved. Original teaching prose/math is
CC BY4.0; validation code is MIT. No licensed ASHRAE text is copied.

## 13. Implementations

Python, Rust and R now provide native retrospective batch screens. The R implementation
was qualified on installed R 4.6.2 and R 4.5.3 against the unchanged independent cases
and the ordinary 97-rule, 3405-case regression. SQL, Axon and CDL remain unavailable.
Cards remain draft; source conformance does not establish commissioned applicability.

The original metadata-intake declaration below is retained as historical evidence,
not current availability:

All six capabilities (Python, Rust, SQL, R, Axon, CDL) are NOT_IMPLEMENTED with null paths.
No evaluator route, conformance badge or commissioned controls are claimed. Portable CDL
expressibility has not been assessed. Cards remain draft with no named reviewers.

## 14. Vectors and unsupported domains

All 151 literal request/expected/authority triplets are downloadable under vectors.
The corpus index under spec/profiles pins their bytes. Seven original kinds are healthy,
fault, boundary, missing, gap, gate_off and irregular. gate_off means eligible OFF/raw-false
time, not an invented operational gate. Original28 hand contracts are summary-only; the
first replay checked trace schema/echo for those28, not full independent trace values.
Expanded cases have367 qualified complete traces and395 qualified summaries in total;
130 adapter refusals are not physical results. Unsupported share above100%, negative
confirmation and fractional-count equality receive explicit range refusals or adjacent
integer controls, never manufactured successes. Frozen coverage.md records these limits.

The additive [original28 trace authority](../../../docs/evidence/openfdd-schedule-runtime-source-contract-20261215/pg17-qualification/original28-traces/README.md)
now supplies independent original PostgreSQL observations for the 28 historical summary-only
controls (262 rows). Together with the 367 expanded traces, all 395 success traces are
qualified. Original inputs and hand summaries remain byte-identical; no candidate output
was used to create that source authority. This does not promote metadata capabilities.
