# Proposed versioned faithful Open-FDD SQL profile

This is a contract proposal for root/peer review, not an implemented schema or delivered rule. Primary semantics are the pinned PostgreSQL templates, not canonical G36 with different thresholds. Existing G36/flatline behavior and profile remain unchanged.

## Discriminator and schema boundary

Add a distinct pipeline alternative selected by immutable profile ID `openfdd-postgres-16b34032-v1` and exact source rule ID. Do not populate fake canonical smoothing/state/mode/test fields that the source does not execute. An illustrative shape is:

```json
{"pipeline":{"profile":{"id":"openfdd-postgres-16b34032-v1","sourceRuleId":"FC1","pollSecondsParameter":"pollSeconds"}}}
```

The schema should use a discriminated union: existing canonical pipeline versus this explicit source profile. Reject unknown profile IDs, mismatched family/rule IDs, mixed canonical/source stage fields and unbound role/parameter references. A versioned profile definition lists fixed source constants, required/optional bindings, role preprocessing and derived diagnostic types. Its semantics and hash are pinned. New upstream pins require a reviewed profile revision rather than silently replacing this one.

Canonical controls use seconds and m³/s, preserving the project SI contract. Original wire tuner keys/units/defaults/bounds remain source metadata. The explicit versioned one-way adapter in si-wire-adapter.md is used identically by native and differential targets; it returns effective wire values and explicit override key sets. pollSeconds defaults to 300s, minimum 1s and approved documented OBA API maximum 86400s. Internal safeguards remain read-only profile constants, preserving the upstream one-timer contract.

## Input and binding policy

Each evaluation is one equipment and an explicitly UTC ordered history. Provide finite numeric values or missing cells, normalize nonfinite numeric inputs to SQL NULL, and reject duplicate/nonincreasing timestamps before execution. Optional columns can be absent and bind to NULL; they must not be fabricated as on. This extends the existing shape-only required-column contract explicitly for source-profile optional bindings. No implicit resampling, averaging or model graph traversal is introduced.

Supply `operating_status` as a distinct, explicitly resolved upstream model proof input. Own fan proof prefers a nonnull `supply_fan_operating_status` cell; otherwise use `supply_fan_command`; otherwise unknown. Both compare literally >0.05. The start/stop command is numeric 0/1, not the percent speed command. Do not apply a new command-range clamp or canonical FC7/13 eligibility rule absent from SQL.

New exact role bindings are own intake OAT, OA damper command, supply-fan start/stop command, resolved operating_status, own operating_mode_status, aggregate terminal-unit total flow, and four dedicated coil-air port temperatures. The aggregate canonical role and design-flow control are m³/s. Explicit one-way SI→wire conversion supplies both native and oracle source L/s operands; actual f64 conversion and strict-boundary effects are documented. Existing AHU actual-total-flow and broad coil reference-station roles are different meanings and are not aliases.

Upstream marks aggregate terminal flow as an extension and coil Haystack entering/leaving tags as nonstandard. Carry those limits honestly; no standard Haystack pipe-air equivalence or automatic MAT/SAT substitution. Current shared roles with identical meaning/units may be reused, but source names and provenance remain explicit.

## Temperature/stateless preprocessing

All source temperature operands are current history values. There are no five-minute trailing mean banks. Coalescing is per source h-CTE, not a generic all-input-required gate: D/C become0 for FC8–13, C/D/H become0 for FC14, D/C become0 for FC15 while H stays nullable, and H becomes0 for FC7. FC5 requires a nonnull H; FC6 additionally requires a nonnull own fan command. A SQL CASE whose tests are false or unknown returns raw 0.

For presentation, prefer a read-only versioned profile operator/operand registry declaring source coalescing and derived diagnostic types, rather than expanding the general operator set. Explicit profile-processed role bindings show the substitutions. Do not present missing command evidence as a measured closed actuator. If using processed references, generalize the validator from "processed requires a smoothing window" to "processed requires a declared profile transformation" for this profile only. Existing staged-operand validation remains unchanged for canonical cards.

## Fixed row-window operational guards

At poll cadence q, mode rows = max(1,ceil(max(MODE_DELAY_MIN,STARTUP_DELAY_MIN)*60/q)); startup rows = max(1,ceil(STARTUP_DELAY_MIN*60/q)). A trailing row window includes the current row. Mode-stable means current fan on and no off/unknown-fan row in that available trailing window. It accepts a partial window at the beginning. Full-startup additionally requires the complete configured row count and all fan-on samples. Neither is canonical elapsed activation, nor does either use the latest served-zone mode-change timestamp.

| Rules | Actual source guards |
|---|---|
| FC1,2,10–15 | mode-stable available row window; mode 10min/startup 0 |
| FC3,5,8,9 | mode-stable plus complete startup window; mode/startup 10min |
| FC6 | complete mode row window; mode 10min/startup 0, but COUNT completeness is explicit |
| FC7 | complete startup window10min only; no mode-stable predicate |
| FC4 | no these fan-restart/startup CTEs; its mode-asof and hourly state logic is separate |

There is no commissioning override or synthetic deadline-row expansion in this profile. A long timestamp gap affects held time and confirmation but does not manufacture fan-off rows or reset the source row windows/state-entry LAG. Irregular fixtures must retain the explicit configured q and demonstrate literal row-window behavior; they must not silently use a median cadence.

## Exact held time and confirmation

For row i, let d_i = t_(i+1)−t_i when positive and <=3600s, otherwise0; the last row has0. FC4 additionally sets d_i=0 when its mode_known flag is 0. No interval is clipped to3600 and no tail duration is invented. A gap >3600 sets gap_after and starts a new streak at the following row.

Use admitted integer microsecond differences and exact NUMERIC/rational accumulation, as specified in pg17-numeric-codec.md; never subtract modern epoch f64 coordinates. Group consecutive equal raw_fault values, breaking after oversized gaps. The source streak accumulator includes the CURRENT row's forward held duration. Confirmed_i = raw_fault_i AND cumulative held seconds in that group >= confirm_min*60. This is retrospective interval labeling, not elapsed-at-observation confirmation. Do not reuse the canonical Confirmation.step timer or reinterpret it as a midpoint transition. `hand-arithmetic.md` freezes discriminating calculations before code.

## FC4 state, calendar-hour and mode-asof operator

Source states 0–4 are its own priority classifier: fan not on =>0; C>0.1 =>3; D>0.5 =>2; H>0 =>4; else1. Commands are percent-wire values, so preserve literal0.1 and 0.5. This differs from both canonical G36 topology classification and the cookbook indicator classifier.

Filter rows to resolved-proof-on samples when require_run_proof>=0.5, then count nonzero destination entries when state differs from the prior proven row. The first proven row has no entry. LAG spans hour boundaries, unproven intervals and timestamp gaps. Aggregate each destination's count in its clock hour; flag every row of an hour if any count exceeds delta_os_max. This operator is batch/retrospective and cannot claim the existing public streaming fold contract.

For reproducibility, bind the SQL connection TimeZone explicitly to UTC and define hour bins [h,h+3600). DATE_TRUNC on timestamptz otherwise depends on the session zone. UTC is an explicit execution binding aligned with timestamp_utc and the UTC pandas index, not a claim that the template itself issues SET TIME ZONE. A different timezone requires a different explicit binding and separate tests.

If every operating_mode_status is NULL in the evaluation window, SQL treats mode as unbound: known/on1 for every row. Otherwise it carries the last nonnull mode at or before each row. Prefix rows before the first observation are unknown. Age<=3600s is known; mode_on is carried value>0.05. Expiry is checked only at actual rows: no synthetic expiry event. The global presence check is itself retrospective. Unknown-mode rows contribute0 held seconds; known-off mode rows remain held/covered but raw 0.

FC4 may use a fully handwritten procedural logic form with original numbered source steps and explicit noStreaming. The read-only profile registry declares its typed derived counters and presentation operands. It is not an input sensor role and must not be mislabeled as canonical `operating_state` or `countTransitions`. The primary profile should record the exact four per-state counts as diagnostics.

## Public source summary versus OBA assessment projection

The actual SQL exposes fault_hours, covered_hours, active_hours and fault_pct. It does not expose the canonical OBA assessment status/reason. Preserve those four source values, including NULL, in an explicit `sourceSummary` extension; differential tests must compare it directly. Common UI assessment status is a separately documented adapter projection, not an upstream result column.

Proposed sourceSummary types: faultHours nullable exact nonnegative decimal string, coveredHours exact nonnegative decimal string, activeHours exact nonnegative decimal string, faultPercent nullable exact nonnegative decimal string. Preserve PostgreSQL NUMERIC output text and scale as specified in pg17-numeric-codec.md; never serialize a nonnull source NUMERIC as a JSON number. The sourceSummary object itself is null when the GROUP BY query returns no row for an empty history; that is distinct from a present no_run_proof row with null fault values and zero covered/active hours. Do not constrain faultPercent<=100 by invented clipping. In ordinary rows, coveredHours=sum(d_i)/3600 regardless of sensor completeness, own-fan off or run-proof off. ActiveHours uses the source proof_active mask: for most rules fan state must merely be known, and either the resolved gate is disabled or operating_status>0.05; FC4 does not require that own-fan-known check. It is not canonical active-on eligibility, and covered can exceed active.

The sample-count coverage floor is 5%, using AVG(fan_on) with unknown => 0; FC4 additionally requires mode_known and mode_on in that sample test. It is not coveredSeconds/activeSeconds. Below the floor, source fault_hours and fault_pct become0 while covered/active values remain. Preserve internal raw/confirmed diagnostics; a zero source result does not establish healthy equipment.

When require_run_proof>=0.5 and COUNT(operating_status)=0, OR COUNT(own status)+COUNT(own command)=0, the source returns faultHours=NULL,faultPercent=NULL,covered=active=0. Treat this as not-assessed/no_run_proof in the separate OBA assessment projection, not PASS. A bound but entirely-off proof is different from no known proof.

Root has frozen this SOURCE-profile projection, separately from canonical sensor-completeness semantics. Preserve literal SQL raw/confirmed arrays and nullable sourceSummary. Common counters are source SI-second totals with the exact source global-noProof/floor suppression applied BEFORE hours conversion, never hours multiplied back to seconds. A separate internalConfirmedHeldSeconds diagnostic keeps the unsuppressed SUM(confirmed*held).

Status precedence is exactly: (1) empty => not_assessed/no_data, counters0 and sourceSummary=null; (2) source faultHours or faultPercent NULL => not_assessed/source_no_run_proof, common counters use source global-noProof zeros; (3) running-sample fraction<0.05 => not_assessed/source_insufficient_running_samples; (4) source activeSeconds<=0 => not_assessed/no_active_time; (5) otherwise fault iff the suppressed source faultSeconds>0, else pass, reason=null. Covered/active use source global-noProof suppression too. Preserve the literal source sample-floor flag and operands, not an invented elapsed coverage ratio.

These statuses describe source screening output, not physical sensor completeness or equipment health. Missing measurements can produce CASE raw0 while held time is still covered; source COALESCE can substitute0 for missing commands. Source-profile schemas explicitly allow covered>active and preserve source faultPercent without a new100% cap. Existing canonical invariants and unknown-input semantics remain intact for canonical cards.

Finite source inputs can overflow a literal PostgreSQL arithmetic operation. Do not silently substitute canonical G36 residual-unknown semantics. Recommended faithful boundary: surface a typed evaluation error and no fabricated assessment/output for unrepresentable source arithmetic; preserve literal grouping. Dedicated negative API cases can cover this separately. Source sourceSummary has no row when PostgreSQL throws.

## Parameter resolution and teaching/runtime boundary

The versioned number codec in pg17-numeric-codec.md preserves rendered literal TEXT, actual NUMERIC/float8 operator routes, decimal division/sqrt rounding, exact microsecond timers and exact decimal sourceSummary strings. Common SI counters are a separately specified single binary64 projection from suppressed exact totals. No blanket f64 or blanket NUMERIC interpretation is faithful.

Native resolution must retain which keys were explicitly overridden, as render_rule.py does. A legacy master changes only unsupplied child controls. Sending every displayed default as an explicit override changes that source precedence. The portal can keep displayed defaults separate from its touched override map (state plumbing, no TypeScript rule math); native code returns effective operands/parameters for the scrubber. All default/range labels remain attributed to the exact SQL catalog, with cookbook differences separately documented.

This profile needs original native batch operators and hand predicates in each language. Do not wrap the upstream Python runtime as the OBA implementation, generate numerical code from ASTs, or claim generic streaming support for retrospective hours. The upstream SQL/pandas remain independently installed comparison targets after the hand-derived source profile and vectors are reviewed.

## Root/peer freeze decisions before cards

1. Review the explicit profile pipeline union and sourceSummary contract. Assessment projection precedence above is root-approved; no fake canonical stages.
2. Review the canonical SI→wire adapter, its source metadata/effective diagnostic values and timestamp precision boundary; pollSeconds1..86400/default 300 is approved.
3. Review read-only profile COALESCE/derived diagnostics and the FC4 numbered procedural form with noStreaming.
4. Approve UTC execution binding, noncausal hour labels and literal forward-confirmation semantics.
5. Approve explicit override-key tracking and fail-closed source arithmetic errors. No owner clarification is needed for faithful-family intent.
