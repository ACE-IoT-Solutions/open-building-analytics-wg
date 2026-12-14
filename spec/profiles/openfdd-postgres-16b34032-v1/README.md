# Faithful Open-FDD PostgreSQL source profile

This additive specification 0.3 profile describes the fifteen AHU SQL variants at
Open-FDD commit 16b34032255f76fc4ff527c094c1b63f6f7085bd. It does not alter the
canonical G36/flatline 0.2 pipeline or its original cards and hand expectations.
The family is attributed source screening, not a new interpretation of G36.

The approved source/type/clock proposal is preserved in
[the contract evidence](../../../docs/evidence/openfdd-profile-proposal/profile-proposal.md)
with exact source pins and independent review. Its approved manifest is
`dd5364155160a431bdddcdd7500973aaa5dd11b0b5e93d2f9183ec08bd24a6ea`.
Approval establishes contract direction; it is not runtime or rule-page acceptance.

The pipeline discriminator is explicit:

```json
{"profile":{"id":"openfdd-postgres-16b34032-v1","sourceRuleId":"FC1","pollSecondsParameter":"pollSeconds"}}
```

The profile cannot contain canonical holdoff, smoothing, coverage, state-gate,
mode-change or commissioning stages. Its literal source row windows, forward
confirmation, retrospective FC4 clock-hour counts, nullable summary and source
coverage semantics remain distinct. No streaming capability is claimed by this
batch interface. FC4 uses numbered procedural presentation, rather than a fake
trailing-transition expression or a canonical operating-state input.

`registry.json` is read-only binding and presentation metadata. It preserves exact
source tuner definitions, original required/optional lists, source SQL hashes,
fixed constants, canonical SI mappings and effective wire operand types. It does
not contain executable predicates, a numerical AST interpreter or generated
expected values. Native predicates must be handwritten after independent literal
hand vectors are reviewed.

Some original registry rows put supply_fan_command in both required and optional
lists. OBA retains those original lists as evidence, then deduplicates with
required winning for COLUMN SHAPE. That does not create a nonnull validity gate.
In FC2/3/5, a null command value can still use the own status fallback. FC6 has an
additional explicit raw-predicate command-nonnull requirement. All missing values,
COALESCE substitutions and CASE false/unknown behavior follow the selected SQL.

A sourceOperand expression leaf names an explicit registry operand. It may refer
to an admitted wire role, an effective wire parameter or an FC4 derived counter.
Math symbols bind the same operand and its wire unit. These are presentation/type
references only. They avoid falsely labeling a coalesced missing command as a
measured zero, a source-derived counter as a sensor, or a L/s wire value as a
canonical m³/s role. Card validation rejects source operands outside this profile.

Canonical role and parameter units remain SI. The exact source wire definitions
and one-way conversions remain explicit. Actual wire parameter literal TEXT and
PostgreSQL NUMERIC/float8 type routes must be retained; RSS and fan-rise ordering
cannot be replaced by a blanket float implementation. The SQL source-summary
NUMERIC fields are exact decimal strings preserving scale and NULL. Exact absolute
and accumulated microsecond ticks are decimal integer strings. Common SI-second
counters are a separately specified single correctly rounded projection from
source-suppressed exact totals, never rounded hours multiplied back to seconds.

`spec/compatibility.json` allows unchanged 0.2 cards alongside this explicit 0.3
source branch. Package capability/version admission and generated frontend types
will be coordinated after source cards and their pre-native hand corpus freeze.
Draft metadata and schema tests alone do not complete any Open-FDD rule page.
