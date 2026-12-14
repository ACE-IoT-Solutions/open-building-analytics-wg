# APAR binding and typed operand draft

This extends the first7338 checkpoint without modifying its pinned files. It is a
schema/API proposal, not an implemented classifier. It applies to the single-duct
hydronic-heating/hydronic-cooling topology in the NIST reports; an absent coil is
an unsupported configuration, not a zero command or an automatically selected mode.

## Context API

Proposed `bind_apar_context(frame, binding, tolerances)` returns original-row
occupied proof, current known mode1–5 or null, normalized current command
operands, reason codes and declared binding provenance. It does not evaluate any
fault predicate. Binding is separate from numeric fault parameters:

```json
{
  "policyId":"oba-apar-context-v1",
  "occupancyColumn":"ahu_occupied_operation_status",
  "mode":{
    "kind":"derived",
    "heatingColumn":"heating_valve_position_command",
    "coolingColumn":"cooling_valve_position_command",
    "mixingColumn":"outdoor_air_intake_damper_position_command",
    "minimumMixingCommand":{"column":"minimum_mixing_command"}
  }
}
```

The minimum may instead be `{ "constant":20 }`, in canonical percent. A constant
must be finite and0≤minimum<100; the same requirement on a dynamic endpoint is
row eligibility, not a global configuration failure. Canonical commands are
0closed–100open percent. Raw electrical endpoints/units must be explicitly
converted at the binding boundary, not guessed by this classifier. It produces
`h=HC/100`, `c=CC/100`, `d=(DMP-minimum)/(100-minimum)` before EWMA. Below-minimum
mixing commands therefore can produce a negative `d`; no clamp is permitted.

Supplied mode alternative:

```json
{"kind":"supplied","column":"apar_operating_mode","classifierId":"oba-apar-context-v1"}
```

A supplied known mode does not require unused heating/cooling/mixing columns for
a temperature-only rule. Commands needed by that rule's own predicate still
require their physical source column/normalization. Qualified external mode
provenance must describe the APAR tolerance/normalization policy; the G36 enum is
not an automatic APAR binding. Derived-mode tolerances and rule tolerances must
come from one resolved configuration when both are used. The exact override/
provenance equality rule needs freeze before native implementation.

Current occupancy accepts only finite numeric0/1; Boolean/text typed cells are
missing, not coerced. CSV adapters may explicitly parse ASCII numeric tokens
before this typed boundary. Known off dominates unavailable commands. Known
occupied requires all derived-classifier commands/endpoints valid; otherwise
context is unknown, never residual5. Finite out-of-range commands/endpoints
are invalid evidence. Residual5 means complete valid evidence with no match.

Strict mode conditions use the same source tolerance names:

| Mode | Current normalized command relation |
|---|---|
|1 |h>eh; d<ed; c<ec |
|2 |h<eh; ed<d<1-ed; c<ec |
|3 |h<eh; d>1-ed; c>ec |
|4 |h<eh; d<ed; c>ec |
|5 |No relation1–4 matches, with complete valid context |

Tolerances are finite0≤value<0.5. Equality with either side of a strict threshold
can legitimately produce known residual5. Missing/nonfinite/Boolean/text inputs
must not be mistaken for that state. Configuration/shape/time errors return
stable code/path/message; dynamic current evidence yields row reason/null mode.
Earliest timestamp error uses numeric original-row order, not lexical pointer
order. Unknown fields are rejected. Pointer escaping follows JSON Pointer.

## Card/presentation schema

Additive0.4 introduces a distinct `pipeline.apar` branch:

```json
{"apar":{"policyId":"oba-apar-table-v1","ruleNumber":1}}
```

A read-only family registry declares each rule's physical inputs, applicable
modes, numeric parameters, derived operands and temporal stages. No runtime
numerical AST interpretation follows from that registry. All capabilities start
absent, and existing runners refuse unavailable APAR before canonical stages.
The immutable Source0.3 `pipeline.profile` meaning stays unchanged.

`aparOperand` references and math symbols use the same declared operand ID and
unit. Examples: `ewma.supplyTemperature` (°C), `ewma.heatingCommand` (1),
`ewma.mixingCommand` (1), `current.changeoverTemperature` (°C), and
`derived.modeTransitionCount` (1). Each declares origin roles, normalization and
processing stage; the mixing operand names both current command and current
minimum endpoint before EWMA. This avoids labeling a normalized fraction as a
mere filtered percentage. Raw role values remain separately inspectable.

Required physical column candidates reuse existing own-AHU roles for SAT, SAT
setpoint, MAT, RAT, local OAT and three command channels. New honest OBA concepts:
occupied-operation status; APAR mode; effective occupied minimum mixing-command
position; economizer fixed changeover temperature. No exact Brick/Haystack/S223
whole-role correspondence will be asserted without checking the pinned ontology.

All one-off/site constants may be materialized as explicit columns by a binding
recipe; that does not make them measured sensors. The fixed-temperature
changeover has no invented numeric default. Minimum outdoor **flow fraction**
remains a separately commissioned rule parameter, default0.1 from6964, and never
comes from a damper-position percentage. The context API does not infer controls,
physical topology, sensor placement, airflow, enthalpy or fan-temperature rise.
