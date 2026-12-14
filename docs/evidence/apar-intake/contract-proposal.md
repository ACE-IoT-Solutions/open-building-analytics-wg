# APAR28 source and role proposal — not frozen

This intake is isolated at main `56132cb0`. No cards, normative schemas, native
kernels, existing vectors, sibling files or Source/G36 metadata have changed.
[Source pins](source-pins.json) identify the exact three reports and sibling
files. [The 28 symbolic records](table-expressions.json) are independently
transcribed definitions, not executable predicates or generated numeric oracles.

## Governing expressions and edition decisions

Recommend retaining `apar.r01`–`apar.r28` and the NISTIR 6964 Table3.1 numbering
(printed25/PDF30), with two explicit later-NIST clarifications:

1. Rule18 in the actual 6964 image prints only the temperature-separation
   prerequisite. Its Table3.2 (printed26/PDF31) nevertheless requires MAT/RAT/OAT
   and groups18 with the outdoor-fraction rule2. TN1924 Table2 (printed3/PDF8)
   supplies the complete guarded fraction comparison. Recommend that complete
   comparison, clearly credited as a later clarification, rather than silently
   treating warm outdoor/return separation alone as a fault.
2. Rules25–28 apply in all occupied modes1–5. TN1924 makes5 explicit. Table3.2
   in6964 lists1–4 for25–27; preserve this edition discrepancy in crosswalks.

Otherwise the 28 table expressions/mode groups match TN1924 Table2 and the
sibling catalog. Keep inclusive saturation/error tests in3/4/13/14/19/20,
strict temperature/command inequalities elsewhere, and the separation guard
`abs(R-O) >= deltaMin` for2/18. A false/unknown separation prerequisite means
unassessed, not a healthy fraction comparison. Never clamp the inferred fraction.
Zero denominator remains unknown even when a configured zero separation allows
it through the first guard. Report finite arithmetic overflow as an explicit
unrepresentable assessment; do not produce an infinite comparison.

Rules9/15 initially use the table's fixed-temperature changeover `co`, which must
be explicitly commissioned. Relative-temperature, fixed-enthalpy and differential-
enthalpy variants are separate future configurations, not inferred replacements.

## Defaults and temporal policy

Recommend table-era defaults from6964 §3.2.3 (printed27–28/PDF32–33): temperature
allowance1.7K, fraction allowance0.3, each command allowance0.02, supply/return fan
rise1.1K, separation5.6K, nominal minimum outdoor fraction0.1, maximum transitions6.
These are published typical values, not proof that a site's settings are suitable.
The changeover and minimum mixing-box command position have no universal default.
A return fan absent from the declared physical path explicitly uses0K; absence
must be declared, not inferred from an unavailable sensor.

6964 does not establish a sampling, EWMA, startup, persistence or missing-data
contract. A useful evaluated family therefore needs a separately named policy.
Recommend an **OBA table APAR policy with explicit2006-derived temporal stages**:
60s cadence; normalized-current-command classification; occupancy delay5400s;
mode stability3600s; EWMA weight0.1; rule persistence3600s for1–27.
Classification, the mode clock and EWMA begin immediately on known occupied
rows: clocks run concurrently, so a continuously true initial mode assesses at
90min and confirms at150min. The literal7365 MODE99 gate instead creates a
sequential90+60min startup; that is a separately documented alternative. These timings
come from IR7365 Table4.1/Appendix1, not G36. Table-era1.7K/6 remain deliberate
choices; later7365's2K/7 are documented configurable variants.

EWMA operates on temperatures, supply target and normalized commands, seeded by
the current value on a mode-entry pulse; it then uses `lambda*current +
(1-lambda)*previous` each admitted minute. Classification uses current commands,
not their EWMAs. Every rule's mathematical operands use its declared EWMAs.
A mode change resets all mode-conditioned EWMAs and rule streaks. Every mode
including known residual5 has the same stabilization delay. Rule28 bypasses
mode stability and rule persistence, following the later pseudocode's structure.

This is not literal Appendix1 parity. That appendix changes fraction-parenthesis
placement, uses strict tests where the tables use inclusive ones, suppresses4/14/20
while3/13/19 are active, swaps26/27 in its evaluation code, and uses an hourly
counter reset. Table expressions should govern the28 cards; none of those changes
should be silently imported. Its `EWMA_RESET` one-shot is interpreted as a
single-cycle event, not a permanently latched reset.

Proposed OBA choices requiring freeze before temporal vectors:

- A sampling discontinuity resets occupancy/mode/streak/banks; the new row begins
  a new sequence. No interpolation, repeated held EWMA updates or G36 max-gap rule.
- Missing/invalid current predicate sensors make raw/confirmed unknown and reset
  only that sensor's EWMA; reseed when it returns. Required-current-input policy
  is separate from historical diagnostics. Valid unrelated banks continue.
- Missing occupancy/commands needed for classification yield unassessed context,
  never mode5. Unknown context resets mode stability, streaks and mode-conditioned
  banks while preserving a valid occupancy clock. Occupancy-off resets all temporal state. Known residual5 means all
  required commands were valid but none of modes1–4 matched.
- Rule28 uses known changes in `(t-3600,t]`; the first known mode is a baseline,
  unknown spans break continuity, and a complete continuous hour is required for
  assessment. This rolling-window convention differs from Appendix1's periodic
  reset; it must be labeled OBA rather than attributed to the table.
- Summaries use occupied, known-applicable durations as active; occupied intervals
  whose mode/evidence is unknown remain active/uncovered, and known other modes
  are excluded for that rule. Startup/stability remain uncovered active time.
  Last sample has no forward duration. Reasons and precedence need explicit hand
  vectors before implementation. No NIST source defines these duration summaries.

Fan-running proof is not an input in the APAR report's occupancy gate; the sibling
adds it. Recommend occupancy-only as the source core. A stricter authoritative-fan
prerequisite may be an explicit OBA option, with no null-status command fallback;
it must not silently remove occupied fan failures from APAR's assessment scope.

## Role and binding API

Existing qualified own-AHU roles can supply discharge/SAT, its current controller
target, mixed, return and local outdoor temperatures, heating/cooling commands,
and outdoor intake/mixing command. Preserve each role's existing meaning and SI
unit. Figure3.1 in6964 (printed22/PDF27) places the supply measurement downstream
of the supply fan and the return measurement at the return/mixing path; document
fan corrections against actual placement, not a generic point-name match.

Add only honest OBA concepts where existing vocabulary cannot express them:

- `ahu_occupied_operation_status`: controller's occupied-operation proof; not a
  people-presence sensor.0/1 only, unknown distinct from off.
- `apar_operating_mode`: APAR-specific known1–5 enum. Do not reuse G36's classifier
  or treat a missing value as residual5. Supplied mode requires explicit APAR
  classifier/policy provenance; derived mode uses the utility below.
- Derived normalized command operands `h`, `c`, `d` are typed context outputs,
  not physical sensor aliases. `h/c` are0closed–1open commands; feedback does not
  substitute. `d` is minimum-referenced mixing demand under the2006 normalization,
  not a claim that a damper physically closes at0.

Propose `bind_apar_context(frame, binding)` outside numeric rule parameters:
`mode: {kind: supplied, column, classifierId}` or `mode: {kind: derived,
heatingCommand, coolingCommand, mixingCommand, minimumMixingCommand}`. Each raw
command binding has explicit source units/endpoints; min/max may be constants or
columns. Command range and degenerate endpoint failures are explicit. Both coils
are required by this topology; no absent-coil inference. The minimum mixing
command may be current controller data (IR7365 Appendix1 lists DMP_MIN as input).
Use `(DMP-DMP_MIN)/(100-DMP_MIN)` after explicit raw normalization, with no clamp;
below-minimum commands can therefore produce negative `d`. Constants with bad
ranges are configuration errors; invalid dynamic endpoints make that row unknown.

Keep minimum ventilation fraction independent from minimum damper position.
6964 lists ventilation percentage as design data;7365's pseudocode substitutes
DMP_MIN/100 for it, which does not establish physical flow equivalence. A flow-
based target or design fraction must be explicitly bound/commissioned. Never
infer a fraction from actuator position. Changeover may initially be a required
constant; dynamic/enthalpy configurations need their own source contract.

## Schema and implementation boundary

A new family stage is needed: current canonical rolling windows do not implement
this EWMA/normalization/mode policy. Recommend a distinct `pipeline.apar` typed
branch with a pinned policy identifier, not `pipeline.profile`: existing profile
routing intentionally means the immutable Open-FDD Source profile. Read-only
APAR operands should declare origin, units, normalization and EWMA stage, so
presentation can distinguish raw percent from normalized/processed command values.
Do not label a normalized EWMA fraction as merely a smoothed physical-percent role.
A small `aparOperand` leaf or equivalent typed derived-context binding is preferable
to stretching sourceOperand outside its guarded Source branch. The approved additive schema version is0.4; existing0.2 and immutable Source0.3
semantics/card bytes remain unchanged. Normal runners must reject unavailable
APAR capabilities before canonical preprocessing.

Native predicates remain handwritten. The classifier/normalizer and temporal
stages need independent hand oracles before rule kernels. Initial oracle layers:
mode/endpoint boundaries; binary-exact threshold comparisons; EWMA recurrence and
mode reset; occupancy/mode/rule delay boundaries; missing role-local banks;
minute gaps; transition left edge/unknown spans; all-unsupported and unknown-proof
summary precedence. All seven minimum kinds still apply to each eventual card.
No kernel, card/schema registration or temporal expected array is authorized by
this proposal itself.
