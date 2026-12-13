# Units and bindings

Rules accept canonical SI only and never convert within a predicate. Temperatures are Celsius;
temperature differences are kelvin; pressure is Pa; flow is m³/s; power is W; elapsed time is s.
Positions, fan speeds and commands are percent 0–100. Statuses are 0/1. State identifiers and
transition counts are dimensionless. QUDT identifiers are recorded in the roles register.

The portal may convert for display and must convert user-entered display values to canonical SI
before calling an evaluator. A display toggle cannot change a parameter's physical magnitude.

| Canonical | Display | Formula |
|---|---|---|
| °C | °F | F = C × 9/5 + 32 |
| K difference | °F difference | dF = dK × 9/5 |
| Pa | inH₂O | inH₂O = Pa / 249.08891 |
| m³/s | cfm | cfm = m³/s × 2118.880003 |
| W | kW | kW = W / 1000 |
| percent | percent | unchanged |

`roles/oba-roles.json` records our view over the pinned upstream vocabulary. Unavailable exact
Brick or Haystack classes must be null with an explanation, not approximated silently. An OBA
extension records an `oba:` grounding, quantity, value type, unit and binding rationale and is
proposed upstream through a traceable issue before claiming upstream membership.

The ontology lock distinguishes full pinned files from curated term witnesses. A curated witness
proves only the included term, never completeness of an ontology or a broad mapping claim.

The derived `zone_group_mode_last_changed_at` role uses UTC Unix seconds, not a duration or a mode
integer. Bind the latest actual change across every served group; unknown history remains null.
The commissioning start parameter uses the same epoch; all delay parameters remain durations.
