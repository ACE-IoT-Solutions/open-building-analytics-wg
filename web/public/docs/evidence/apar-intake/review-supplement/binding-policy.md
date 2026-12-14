# APAR reviewed binding clarification

This is a separate pre-native policy overlay. Complete77826 and boundary979b
remain immutable. No schema or numerical implementation exists yet.

Supplied mode does not manufacture heating, cooling or mixing-command operands.
A rule using h/c/d still needs explicit corresponding raw command bindings and,
for d, its effective current minimum endpoint (constant or column), with hardware/
controller provenance. Normalize each current command before its role-local EWMA.
A temperature-only supplied-mode rule need not bind unused predicate commands.

Supplied classifier identity must match `oba-apar-table-v1` and declare the exact
three classification tolerances used by the resolved evaluation configuration.
Each must be a typed finite binary64 number in its valid domain. Compare their
numeric binary64 values directly; no decimal rounding, hidden allowance, nearest
accepted setting, or tolerance-based metadata comparison is permitted. Numeric
signed zeros compare equal. A policy/version or tolerance mismatch is a typed
configuration error before any row is evaluated.

Invalid static metadata (unbound required operand, invalid endpoint source shape,
unsupported classifier policy, mismatched tolerances) rejects configuration.
Structurally valid bindings whose current cells are missing/invalid produce row
unknown, never residual mode5 or an invented command. A requested column absent
from the frame is a structural input error, distinct from a present null cell.
Known off occupancy retains its reset precedence over missing command cells.

The hardware ID is nonempty and explicit. If reserved equipment_id is supplied,
its original string values must identify that declared AHU, not merely be uniform.
The supplement establishes matching and uniform-wrong-label controls. An optional
explicit alias mechanism was mentioned in the draft, but its field spelling and
validation are not frozen: no alias inference or implicit acceptance is authorized
by these controls. Resolve that API detail before implementing the binding schema.
