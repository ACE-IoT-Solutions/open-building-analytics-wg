# Available economizing is not delivered

When the commissioned economizer method calls for economizing and cooling demand is present, limited damper opening or a low thermal outdoor fraction can identify insufficient delivery. The sensor collectors must qualify the current row first.

## Why it matters

Missed free cooling can leave a mechanical cooling load that outdoor air could help meet. See the cited PNNL section; no field savings or diagnostic-accuracy claim is made.

## Applicability and complete input scope

Both sensor collectors run before downstream collection on every globally eligible current row, independently of whether a leaf is applicable. Mixing uses 1800seconds/at least 20observations. Fully-open collection requires current damper>90, observed 300-second stabilization and more than 20 post-stabilization observations. Each matching failure latch survives missing/OFF/gap/closing and is repaired only by its own pass or a new call. Positive qualification is currently usable only through age 3600seconds. Downstream banks use 1800seconds/at least 10observations and must remain strictly below 3600seconds maximum span; a duration-ready short count is retained.

Cohorts are fixed, nonempty and ordered, with explicit member hardware IDs, columns, units and provenance. No missing member is dropped and zero pump commands remain in the mean. Status ANY means any known numeric 1 is ON, all known 0 is OFF, otherwise unknown. An explicitly selected complete mean-speed proof is a different permitted air/economizer binding; there is no dynamic fallback. Declared equipment identity remains text, and numeric members cannot alias its reserved identity column. Required-role availability alone does not establish any of these qualifications.

## Governing relations and source units

The page's equation and symbol table are read-only labels for qualified completed-window metrics and resolved source wire parameters. They are not an executable AST. The procedural graph retains admission, qualification, timing, count/quality and short-circuit decisions separately. False eligibility is not taught as a healthy predicate.

Canonical measurements and overrides use SI. Each temperature member converts by `(C * binary64(9/5)) + 32`, with rounding after both operations; temperature differences multiply by the same 1.8 without adding32. Pressure uses `Pa / 249.08891` for inH2O or `Pa / 6894.757293168` for psi, never a rounded reciprocal. Convert members first, then sum in declared order, divide, and aggregate rows chronologically. Arithmetic sample means are not held-time weighted means. Thermal outdoor fraction is the mean of paired row ratios followed by100, not a ratio of mean temperatures. Unoccupied run percentages use 100*ONcount/unoccupiedCount. Zone and thermal fractions use per-row ratios, then the chronological mean, then 100. Never reassociate, clip, drop a member or rescue an overflow with later cancellation.

The parameter table shows canonical SI defaults and machine/API envelope bounds. The exact domain, source default/unit, source locator, effective-wire check and conditional binding scope remain in the policy registry. A displayed zero machine lower endpoint does not override a strictlypositive domain. Dynamic attempted overflow is unassessed with qualified arithmetic evidence; skipped arithmetic is not an error. Static nonfinite conversions and invalid ordered envelopes refuse configuration.

## Timing and missing evidence

Ordinary EOF does not trigger a ready OLD bank or invent a future observation. A real gap above 300seconds resets collectors under this group policy. Only actual nonempty aborted banks are reported.

Unknown numeric cells, absent optional targets, unavailable arithmetic and skipped comparisons are distinct. Optional tracking does not gate ordinary leaves. Unselected optional streams are not converted or summed, even when validly bound. A target denominator of signed zero makes the tracking percentage unavailable while preserving computed paired means; it does not fabricate zero error or suppress an independent ordinary leaf.

## Worked hand example

`econ-insufficient-economizing-fault` contains 51 original observations. The original case/expected JSON and compactRLE are downloadable without a CSV or a raw/confirmed adapter. These are literal hand expectations, not results from an available C6 implementation.

First21 globally eligible rows0..1800/90s establish a mixing pass at1800; MAT is betweenO/R for every initial row, so neither same-side sensor-fault conjunction holds. Damper<=90 needs no open pass. That newly passing CURRENT1800 row enters selected downstream bank before returning. Thirty subsequent60s rows1860..3600 complete its31samples/span1800, clear after assessment. Mandatory mixing independently holds30newrows1860..3600/span1740, stillpending. Current positivepassAt1800 remains fresh. Unselected sensor outcomes are not emitted as leaf verdicts. Favorable R86-O50=36>1 and cooling100>5 admit this leaf. D50<80 is known fault; no thermalQ computation is forced.

Recorded hand bounds and actual emission:

- `econ.insufficient-economizing`: observed bounds `1800000000` to `3600000000` microseconds, 31 observations; emitted only at original `3600000000`; hand status `fault`.

Named hand metrics, including explicit skipped states:

- `meanDamper`: 50 %.
- `meanThermalOutdoorFraction`: not_evaluated / short_circuit.

## False positives, limits and tuning

Stable loads can legitimately produce a constant target or a persistent command pattern. Sensor bias, wrong active targets, incomplete cohorts, schedule mistakes and wrong units can imitate the symptom. Inspect the observed input, eligibility, companions and quality before changing a target; no commissioned control action is provided. Tune only declared functional parameters with an explicit source or commissioning basis. The OBA maxgap 300, startup 900 and positive freshness 3600 are fixed v1 policy controls, not hidden sliders.

## Likely causes and next checks

- Commissioned dry-bulb method and enable conditions
- Damper command, physical response and air path
- Thermal fraction validity and temperature qualification

## Variants and source conflicts

No admitted same-condition variant is asserted. The plant/economizer teaching material provides context, not a substitute equation.

Related screens may use different operands, units, directions, windows or qualifications; a link does not establish numerical equivalence. PNNLprose/figures and the pinned VOLTTRON applications differ in documented places. The selected corrected policy retains the full parent timing/count contract, explicitly resolves the source conflicts, and is not literal agent execution. The complete source ledger and operational selections are retained with the immutable pre-native evidence. Source-unit means and completed records remain distinct from faithful Open-FDD `sourceSummary` decimalstrings and from canonical G36 duration summaries.

## Provenance, licence and implementation boundary

Primary locator: PNNL-27338 3.3.1–3.3.2, Figure3.4. The pinned report, read-only source inventory, explicit OBA selections and independently authored hand evidence are linked from the family policy. No source PDF, copied flowchart artwork or blanket source-code licence is redistributed. Original prose/diagrams are CC-BY-4.0.

Python and Rust now provide handwritten native completed-window batch APIs with an explicit commissioned binding. The card remains draft; regression and independent literal conformance evidence do not establish field accuracy. SQL, R and Axon remain unavailable, and the current CDL profile is not expressible. Language availability follows the implementation table. The C6 ten-field result has no raw/confirmed/fault-duration mapping; generic alarm APIs direct callers to the separate completed-window interface after checking availability. This page does not establish certification, legal applicability or readiness for a building.
