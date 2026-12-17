# Private native APAR relation interface

All28 cards remain unavailable. These are source-stage relation definitions,
before backend parsing or scientific execution. SQL owns classification and all
scientific state; a loader only validates and binds source values.

`apar_input` has one original-order row per admitted observation. `source_row`
is a unique zero-based BIGINT, `unix_seconds` a finite DOUBLE PRECISION preserving
the original binary64 bits, and these nullable DOUBLE PRECISION columns:
`occupied_value`, `supplied_mode`, `heating_command`, `cooling_command`,
`mixing_command`, `minimum_command`, `supply_temperature`, `mixed_temperature`,
`outdoor_temperature`, `return_temperature`, `supply_target`,
`changeover_temperature`. A NULL evidence cell
means nonnumeric/nonfinite/missing original evidence. Original kinds still live
in the transport's immutable original frame for diagnostics/refusals. A finite
out-of-range command is retained, so SQL distinguishes invalid from missing.
Unit conversion and numeric guessing are forbidden. Absent physical inputs are
NULL; configured minimum commands are explicitly materialized from the binding.

`apar_params` is exactly one row: `rule_number` INTEGER, `context_kind` TEXT
(`supplied` or `derived`), and finite typed parameter columns `eh`, `ec`, `ed`,
`weight`, `occupancy_delay`, `mode_delay`, `rule_delay`, `et`, `fs`, `fr`,
`delta_min`, `ef`, `fmin`, `maximum_transitions`. Only card-declared parameters
are accepted publicly. Unused internal parameter columns may be NULL; SQL must
not treat an unused NULL as an absent required operand. The loader resolves card
defaults and explicit binding, without evaluating numerical expressions.
Rules9/15 use the current explicitly supplied changeover-temperature column,
not a batch parameter or EWMA. Its absence is missing current evidence.

`apar_allowed_modes(mode INTEGER)` contains exactly the selected registry row's
allowed modes. `apar_bank_roles(symbol TEXT)` enumerates only the selected rule's
EWMA operands. These are trusted symbolic metadata, not executable ASTs.

Qualified finite-input IEEE functions come from the previously reviewed native
SQL primitives under `oba_fcu_primitive`: `op_add`, `op_sub`, `op_mul`, `op_div`,
`finite_value`. APAR source uses their arithmetic interface only. The dependency
must be included byte-exact in a later installed APAR artifact; no FCU classifier,
history, timing, admission or output code is imported. Primitive result overflow
is retained as infinity until the scientific consumer detects it. No process or
database exception is converted to a healthy screening answer.

Each stage uses explicitly named fields. New materialized tables must preserve
original row order via source_row; SQL storage order is never an ordering promise.
Recursive EWMA links use source_row, not a rounded timestamp or generated grid.
Output sorting is always explicit. Timestamp subtraction uses the native guarded
primitive so an allowed extreme raw-clock discontinuity cannot crash PostgreSQL
before it is classified as a non-60-second link.
