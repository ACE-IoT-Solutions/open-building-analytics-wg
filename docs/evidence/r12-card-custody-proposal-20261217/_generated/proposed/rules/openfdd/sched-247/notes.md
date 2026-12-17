# Predominantly running equipment with sufficient proof

## 1. Plain description

Equipment stays proven on for a high share of known runtime. Missing proof remains unknown and must pass a completeness check before assessment. Educational reference screening logic, not commissioned controls.

## 2. Why it matters

Persistent operation can indicate an ineffective shutdown schedule. Continuous service can also be intentional. No numerical savings, wear rate or comfort improvement is claimed.

## 3. Applicability

Registry equipment kinds: ahu, vav, zone_other, chiller, boiler, heatpump. One equipment, explicit
site/tenant, cadence and binding witness are required. No global operational gate,
occupancy inference, feeder proof, weather substitution or startup holdoff is added.
OFF samples remain observations. Empty history is an adapter refusal. Card required roles
identify binding context; they do not introduce a source missing-column refusal.

## 4. Inputs and binding custody

This rule uses its ranked own-equipment proof signals. It does not use occupancy, zone temperature or zone satisfaction. The chiller power adapter applies only when that listed proof signal is supplied.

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
K_i=h_i[\mathrm{known}_i],\quad Q=(\sum K_i\ge0.9\max(W,86400))\land(100\sum K_iO_i/\sum K_i\ge p),\quad R_i=Q\land O_i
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

Defaults/ranges preserve literal registry digits from parameters/sched-247.json in the pinned
source packet. Slider steps are display only; admitted numeric values are not quantized.
confirm_seconds converts through renderer confirm_min by /60. pollSeconds>=1 is separate
provenance and never extends the last sample. No retired controls or extra tuner is admitted.

| Parameter | Default | Inclusive range | Unit |
|---|---:|---|---|
| always_on_pct | 95.0 | 80.0..100.0 | % |
| confirm_seconds | 3600.0 | 0.0..3600.0 | s |

## 8. Worked example

[Literal request](vectors/original28-fault/request.json),
[hand expected](vectors/original28-fault/expected.json),
[authority](vectors/original28-fault/authority.json).

| Elapsed t (s) | Physical hold (s) | Raw | Inclusive prefix (s) | Confirmed | Fault hold (s) |
|---:|---:|---|---:|---|---:|
| 0 | 3600 | true | 3600 | true | 3600 |
| 3600 | 3600 | true | 7200 | true | 3600 |
| 7200 | 3600 | true | 10800 | true | 3600 |
| 10800 | 3600 | true | 14400 | true | 3600 |
| 14400 | 3600 | true | 18000 | true | 3600 |
| 18000 | 3600 | true | 21600 | true | 3600 |
| 21600 | 3600 | true | 25200 | true | 3600 |
| 25200 | 3600 | true | 28800 | true | 3600 |
| 28800 | 3600 | true | 32400 | true | 3600 |
| 32400 | 3600 | true | 36000 | true | 3600 |
| 36000 | 3600 | true | 39600 | true | 3600 |
| 39600 | 3600 | true | 43200 | true | 3600 |
| 43200 | 3600 | true | 46800 | true | 3600 |
| 46800 | 3600 | true | 50400 | true | 3600 |
| 50400 | 3600 | true | 54000 | true | 3600 |
| 54000 | 3600 | true | 57600 | true | 3600 |
| 57600 | 3600 | true | 61200 | true | 3600 |
| 61200 | 3600 | true | 64800 | true | 3600 |
| 64800 | 3600 | true | 68400 | true | 3600 |
| 68400 | 3600 | true | 72000 | true | 3600 |
| 72000 | 3600 | true | 75600 | true | 3600 |
| 75600 | 3600 | true | 79200 | true | 3600 |
| 79200 | 3600 | true | 82800 | true | 3600 |
| 82800 | 3600 | true | 86400 | true | 3600 |
| 86400 | 0 | true | 86400 | true | 0 |

Each hold is3600s so the first inclusive prefix already reaches confirm3600. Known24h>=.9*24h. All24h are fault.

Expected exact rational summary: {"fault_hours": "24", "covered_hours": "24", "fault_pct": "100", "assessment": "assessed", "window_hours": "24", "proven_on_hours": "24", "proven_off_hours": "0", "unknown_hours": "0"}.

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

- Review shutdown schedules, overrides and continuous-service requirements.
- Check whether the highest-priority proof is stuck or bound to another motor.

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

Original Open-FDD upstream16b34032255f76fc4ff527c094c1b63f6f7085bd; locators: sched247_always_on.sql:19–140; cookbook _sched247:163–222; helpers:91–135.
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

All 118 literal request/expected/authority triplets are downloadable under vectors.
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
