# Hot-water supply and return temperatures have a small signed difference

A shortfall from the declared supply-return difference can identify a distribution or load-matching problem. The paired difference is signed, and a negative difference is not repaired by an absolute value.

## Why it matters

Poor temperature separation can indicate ineffective delivery or incorrect measurement and control context. See the cited PNNL section; no field savings or diagnostic-accuracy claim is made.

## Applicability and complete input scope

Boiler status proof is explicit; there is no pump-speed substitute or added low-load gate. known OFF skips unused numeric evidence. known ON needs every pressure/supply/return/pump member before strict source envelope checks2.5<DP<25psi,125<S<190F and115<R<180F. Outdoor temperature belongs only to the pressure leaf. Ordinary parent windows append current before readiness and use 7200seconds/at least 20observations. The published standalone60-minute leaf timing is a documented variant, not the selected parent.

Cohorts are fixed, nonempty and ordered, with explicit member hardware IDs, columns, units and provenance. No missing member is dropped and zero pump commands remain in the mean. Status ANY means any known numeric 1 is ON, all known 0 is OFF, otherwise unknown. An explicitly selected complete mean-speed proof is a different permitted air/economizer binding; there is no dynamic fallback. Declared equipment identity remains text, and numeric members cannot alias its reserved identity column. Required-role availability alone does not establish any of these qualifications.

## Governing relations and source units

The page's equation and symbol table are read-only labels for qualified completed-window metrics and resolved source wire parameters. They are not an executable AST. The procedural graph retains admission, qualification, timing, count/quality and short-circuit decisions separately. False eligibility is not taught as a healthy predicate.

Canonical measurements and overrides use SI. Each temperature member converts by `(C * binary64(9/5)) + 32`, with rounding after both operations; temperature differences multiply by the same 1.8 without adding32. Pressure uses `Pa / 249.08891` for inH2O or `Pa / 6894.757293168` for psi, never a rounded reciprocal. Convert members first, then sum in declared order, divide, and aggregate rows chronologically. Arithmetic sample means are not held-time weighted means. Thermal outdoor fraction is the mean of paired row ratios followed by100, not a ratio of mean temperatures. Unoccupied run percentages use 100*ONcount/unoccupiedCount. Zone and thermal fractions use per-row ratios, then the chronological mean, then 100. Never reassociate, clip, drop a member or rescue an overflow with later cancellation.

The parameter table shows canonical SI defaults and machine/API envelope bounds. The exact domain, source default/unit, source locator, effective-wire check and conditional binding scope remain in the policy registry. A displayed zero machine lower endpoint does not override a strictlypositive domain. Dynamic attempted overflow is unassessed with qualified arithmetic evidence; skipped arithmetic is not an error. Static nonfinite conversions and invalid ordered envelopes refuse configuration.

## Timing and missing evidence

Ordinary EOF does not trigger a ready OLD bank or invent a future observation. A real gap above 300seconds resets collectors under this group policy. Only actual nonempty aborted banks are reported.

Unknown numeric cells, absent optional targets, unavailable arithmetic and skipped comparisons are distinct. Optional tracking does not gate ordinary leaves. Unselected optional streams are not converted or summed, even when validly bound. A target denominator of signed zero makes the tracking percentage unavailable while preserving computed paired means; it does not fabricate zero error or suppress an independent ordinary leaf.

## Worked hand example

`hw-low-delta-default-fault` contains 25 original observations. The original case/expected JSON and compactRLE are downloadable without a CSV or a raw/confirmed adapter. These are literal hand expectations, not results from an available C6 implementation.

The scalar witnesses deliver exact 150°F and145°F from admitted canonical°C. Each paired difference is5°F exactly. The chronological sum of25 copies5 is125 exactly and125/25=5. Deficit20-5=15>10 is true. The inclusive120-minute append-current parent has25 observations at0,300,...,7200s; no link exceeds300. Closure is7200s, span7200s, count25>=20. Parent pressure10psi, supply150°F and return145°F are inside their published envelopes. Proof1 on every row. The bank clears after the completed current row; no ordinary pending bank or aborted bank remains. Optional target absent makes only the tracking companion unassessed.

Recorded hand bounds and actual emission:

- `hw.temperature`: observed bounds `0` to `7200000000` microseconds, 25 observations; emitted only at original `7200000000`; hand status `fault`.

Named hand metrics, including explicit skipped states:

- `meanPairedWaterDelta`: 5 °F difference.
- `deltaDeficit`: 15 °F difference.

## False positives, limits and tuning

Stable loads can legitimately produce a constant target or a persistent command pattern. Sensor bias, wrong active targets, incomplete cohorts, schedule mistakes and wrong units can imitate the symptom. Inspect the observed input, eligibility, companions and quality before changing a target; no commissioned control action is provided. Tune only declared functional parameters with an explicit source or commissioning basis. The OBA maxgap 300, startup 900 and positive freshness 3600 are fixed v1 policy controls, not hidden sliders.

## Likely causes and next checks

- Supply/return identity, calibration and alignment
- Bypass paths and actual heat delivery
- Boiler proof and the complete parent envelope

## Variants and source conflicts

No admitted same-condition variant is asserted. The plant/economizer teaching material provides context, not a substitute equation.

Related screens may use different operands, units, directions, windows or qualifications; a link does not establish numerical equivalence. PNNLprose/figures and the pinned VOLTTRON applications differ in documented places. The selected corrected policy retains the full parent timing/count contract, explicitly resolves the source conflicts, and is not literal agent execution. The complete source ledger and operational selections are retained with the immutable pre-native evidence. Source-unit means and completed records remain distinct from faithful Open-FDD `sourceSummary` decimalstrings and from canonical G36 duration summaries.

## Provenance, licence and implementation boundary

Primary locator: PNNL-27338 4.6.1–4.6.2, Figure4.13. The pinned report, read-only source inventory, explicit OBA selections and independently authored hand evidence are linked from the family policy. No source PDF, copied flowchart artwork or blanket source-code licence is redistributed. Original prose/diagrams are CC-BY-4.0.

Python and Rust now provide handwritten native completed-window batch APIs with an explicit commissioned binding. The card remains draft; regression and independent literal conformance evidence do not establish field accuracy. SQL, R and Axon remain unavailable, and the current CDL profile is not expressible. Language availability follows the implementation table. The C6 ten-field result has no raw/confirmed/fault-duration mapping; generic alarm APIs direct callers to the separate completed-window interface after checking availability. This page does not establish certification, legal applicability or readiness for a building.
