# APAR identifier and hardware policy clarification

This separately pinned clarification intentionally supersedes the ambiguous
classifier-policy sentence in review-supplement/binding-policy.md. It changes no
frozen numerical oracle and introduces no executable schema or kernel.

The identities have distinct purposes and must not be compared to each other:

- `contextBinding.classifierId` is `oba-apar-context-v1`.
- `evaluation.policyId` is `oba-apar-table-v1`.
- Supplied-mode provenance declares both `classifierId` and `policyId`, plus the
  exact heating, cooling and mixing classification tolerances.

Compare supplied classifier ID to the configured classifier ID and supplied
assessment-policy ID to the configured assessment-policy ID. Both must match;
classification tolerances must match the resolved evaluation configuration by
finite binary64 numeric equality, with no hidden rounding or epsilon. Signed
numeric zero compares equal. Mismatch is a configuration error before input rows.
Supplied modes cannot substitute for required current command/minimum operands.

Version1 supports no equipment aliases. Every supplied reserved `equipment_id`
string must exactly equal the explicit nonempty declared `equipmentId`.
Numeric-looking labels remain distinct strings. Uniform wrong labels and mixed
labels are both refused. Unknown alias configuration fields are configuration
errors. This supersedes earlier draft language suggesting a possible caller alias.
