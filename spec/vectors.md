# Golden vectors

Each card's `vectors/<case>/` holds UTF-8 `input.csv`, `case.json`, and `expected.json`.
CSV has `timestamp_utc` and role columns, decimal SI values, and empty cells for missing values.
With existing outer-trimming behavior retained, numerical CSV cells use the portable ASCII decimal grammar
`[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?`. Underscore separators,
Unicode numerals, hexadecimal and Boolean text are not decimal SI observations and remain
missing, as do values whose binary64 conversion is nonfinite. Typed numerical APIs remain strict: this
explicit CSV text conversion is not permission to infer numbers from typed strings or Booleans.
Preserve correctly rounded decimal-to-binary64 neighbors; do not round through a shorter text form.

Case metadata obeys `vector-case.schema.json`; expected output obeys
`vector-expected.schema.json`. Array lengths equal CSV rows. Booleans are JSON true/false/null.
Summary fields and elapsed-time arithmetic follow `semantics.md`.

Each rule requires healthy, fault, boundary, missing, gap, gate_off and irregular cases. Supply
one exact equality boundary for every strict or inclusive predicate comparison, a null for each
required role, and a gap that breaks a confirmation streak. Cases may override declared
parameters to keep timing inspectable, but at least one case must exercise card defaults.

`basis.kind` is hand-derived (show arithmetic in derivation or notes), source-example (cite a
registered document and locator), oracle (name an independent pinned implementation), or regression
(expected output produced by our own evaluator). Regression cases do not establish conformance.
Our slice expected arrays are written from explicit timing and threshold reasoning, not captured
from any runtime implementation. A second reviewer must still approve hand-derived boundaries
before source review is complete.

Level 1 compares all summary fields. Level 2 additionally compares every series entry exactly.
SQL may declare Level 1 with a recorded reason where a series is impractical. Every language must
reach Level 1; series-producing implementations must reach Level 2. Duration tolerance is
`absoluteSeconds` from the case, defaulting to zero in these vectors. A nonzero tolerance may be
at most one documented polling interval unless the independent source justifies more. Status,
reason, booleans and nulls compare exactly regardless of duration tolerance.

Keep cases small and human-readable. Larger independently sourced datasets belong under
`conformance/datasets` with attribution, source hash, retrieval and conversion scripts. A known
fault injection is illustrative evidence, not proof that a rule equation is faithful to a standard.
