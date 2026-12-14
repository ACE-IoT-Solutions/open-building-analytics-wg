# Recursive logic schema factoring

This isolated metadata-only delta starts from the complete frozen C3 source snapshot at
`/tmp/oba-c3-ahu-remaining-20261214`, master SHA256
`5bd8f6db51abc3d4fdbd9bd2d5696bcedcec5e4ddaf8d082fcd82e7e5c968d15`.
All 1,635 pinned source paths matched before the change. Neither that snapshot nor the shared
checkout was edited. The source count is 369 plus 1,005 canonical cases: 1,374 total. The
source author's separate count-only correction is retained; no old manifest was rewritten.

## Narrow change and equivalence argument

The old recursive expression schema has a nested `oneOf` with 26 operator alternatives.
Each alternative repeats `args.items → expression`. JSON Schema validation may descend through
arguments while collecting an earlier mismatching alternative's errors, even when its `op`
constant has failed. Alternatives after a successful branch can short-circuit differently;
this is not a claim that every branch always visits every child. One preauthored `abs` control
produced six expression-reference visits under the old schema and two under the new schema.

The new operation definition validates the common object shape and recursive argument items
once. `op` is the exact original enum. Nonrecursive `if/then` groups impose the exact original
arity for each operator. No operator, leaf, extra-key policy, top-level form or profile rule
was added or removed.

For a structural proof, all operator branches have the same required keys, object type,
additional-properties restriction and recursive argument-item predicate. Their distinct `op`
constants make them disjoint. The union therefore accepts precisely a common valid object
whose op belongs to that finite set and whose array satisfies its selected arity. Factoring
that common conjunction out preserves membership. Induction on finite expression depth then
preserves recursive argument validity. The regression checks compare every original
operator's arity with its unique factored group and prove all remaining schema content equal.
This is a validity-equivalence claim; diagnostic wording and schema error locations may change.

`sourceOperand` remains the same shared leaf. Admission still requires the existing explicit
source-profile pipeline in `source_profiles.py`; canonical cards cannot acquire source operands.
No source-profile exception was added to canonical semantics or dimensional checks.

## Independent controls and measured observations

Before editing the schema, 241 literal shape controls were authored: all 26 operators, valid
minimum and extra arities, wrong arities, missing keys, extra properties, nonarray arguments,
invalid children, all leaf forms, unknown operators, procedural forms and nested mixed trees.
The independent arity table, fixture pin and original schema are retained here. These are JSON
shape controls, never numerical fault oracles or private-codec results.

| Observation | Original | Factored |
| --- | ---: | ---: |
| All 241 control verdicts | 25.1524 s, all matched | 0.03755 s, identical verdicts |
| All 31 card logic objects | Full scan bounded/interrupted | 0.02345 s, all valid |
| Completed original card subset | 22 cards, 35.4429 s | Same 22 verdicts valid |

The original scan completed all 16 canonical cards and six source cards. The next source FC15
object alone ran for at least 66.4 seconds before the bounded investigation stopped it.
Its completion time is not invented; the original full scan was not completed here. The frozen
source author's independent full validator had already passed all 31. The new full card and
all-vector validator passes locally. These wall-clock observations used Python 3.13 and
jsonschema 4.26.0 on this host. No timing gate, threshold relaxation or numerical speed claim
was introduced. `compare.py --include-old` offers per-card subprocess budgets for reproduction.

## Canonical-test integration issue

The existing canonical schema tests initially failed collection because they read `required`
directly from the expected-output schema. C3 wraps the unchanged canonical and source output
shapes in `oneOf`. The narrow test adaptation reads required fields from the canonical branch
and searches nested union error contexts for their named rejection. It changes no expected
value or accepted input. The original test and failure log are retained separately.

Final checks:

- 353 focused tests passed in 13.15 s: 243 factoring/profile-boundary checks, 45 existing source
  schema tests and 65 canonical schema/reference regressions.
- 31 cards and all 1,374 vector fixtures pass structural validation; 30 roles pass pinned terms.
- Ruff and explicit Pyrefly checks of the three changed/new Python files pass with zero errors.
- Authored files remain below 500 lines. No native build or fault execution was needed.
- All 16 canonical and 15 source cards are byte-identical to the frozen snapshot, as are the
  3,015 canonical and 1,107 source case/input/expected files and complete role/profile registries.

Only `spec/logic.schema.json`, `conformance/tests/test_logic_schema_factoring.py` and the narrow
`conformance/tests/test_schemas.py` adaptation are maintained source changes. Other new files
are scoped evidence and reproduction controls. No predicates, native packages, diagrams,
source bindings, card statuses, private codec, oracle arrays or reports changed.

Reproduce from this isolated root:

```sh
uv sync --locked
uv run pytest -q conformance/tests/test_logic_schema_factoring.py \
  conformance/tests/test_source_profile_schema.py conformance/tests/test_schemas.py
uv run python scripts/validate_cards.py
uv run python scripts/validate_roles.py
uv run python docs/evidence/logic-schema-factoring/compare.py
# Optional slower bounded original comparison:
uv run python docs/evidence/logic-schema-factoring/compare.py --include-old --card-budget 5
```
