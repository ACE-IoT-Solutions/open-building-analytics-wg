# Motor runtime outside occupancy with satisfied zones

## 1. Plain description

An own motor runs while explicit occupancy is unoccupied and the supplied satisfied-zone share reaches its threshold. Unknown proof, occupancy or satisfaction removes that interval from coverage. Educational reference screening logic, not commissioned controls.

## 2. Why it matters

The comfort qualifier can guide investigation of schedule opportunities. Incorrect zone aggregation can mislead the screen. No numerical savings, wear rate or comfort improvement is claimed.

## 3. Applicability

Registry equipment kinds: ahu, chiller. One equipment, explicit
site/tenant, cadence and binding witness are required. No global operational gate,
occupancy inference, feeder proof, weather substitution or startup holdoff is added.
OFF samples remain observations. Empty history is an adapter refusal. Card required roles
identify binding context; they do not introduce a source missing-column refusal.

## 4. Inputs and binding custody

This rule uses occupancy, zone satisfaction and its own ranked motor proof. It does not use current, chiller power or feeder proof.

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
A_i=[O_i,U_i,z_i\ne\mathrm{NULL}],\quad R_i=A_i\land O_i\land U_i\land(z_i\ge100q-10^{-9})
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

Defaults/ranges preserve literal registry digits from parameters/sched-motor-offhrs.json in the pinned
source packet. Slider steps are display only; admitted numeric values are not quantized.
confirm_seconds converts through renderer confirm_min by /60. pollSeconds>=1 is separate
provenance and never extends the last sample. No retired controls or extra tuner is admitted.

| Parameter | Default | Inclusive range | Unit |
|---|---:|---|---|
| confirm_seconds | 1800.0 | 0.0..3600.0 | s |
| zone_sat_fraction | 0.5 | 0.1..1.0 | 1 |

## 8. Worked example

[Literal request](vectors/original28-fault/request.json),
[hand expected](vectors/original28-fault/expected.json),
[authority](vectors/original28-fault/authority.json).

| Elapsed t (s) | Physical hold (s) | Raw | Inclusive prefix (s) | Confirmed | Fault hold (s) |
|---:|---:|---|---:|---|---:|
| 0 | 600 | true | 600 | false | 0 |
| 600 | 600 | true | 1200 | false | 0 |
| 1200 | 600 | true | 1800 | true | 600 |
| 1800 | 0 | true | 1800 | true | 0 |

Raw all true. Current-inclusive held prefixes 600,1200,1800,1800 s; confirmed false,false,true,true. Only third 600s hold counts fault: 600/3600=1/6 h; 100*600/1800=100/3 percent.

Expected exact rational summary: {"fault_hours": "1/6", "covered_hours": "1/2", "fault_pct": "100/3"}.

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

- Inspect motor overrides, occupancy and the actual serving relationship.
- Audit zone satisfaction band, numerator, denominator, missing-zone policy and timestamp alignment.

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

Original Open-FDD upstream16b34032255f76fc4ff527c094c1b63f6f7085bd; locators: sched_motor_offhrs.sql:21–128; cookbook:138–160; ranked helper:113–135.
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

All 147 literal request/expected/authority triplets are downloadable under vectors.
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
