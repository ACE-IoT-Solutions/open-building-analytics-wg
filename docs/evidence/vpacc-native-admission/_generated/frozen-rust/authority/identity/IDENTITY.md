# Fixed VPACC rule identity clarification

This source-only clarification is adopted before either private candidate is frozen.
It adds no histories, expectations, branches or source arithmetic.

The three registry channel strings ARE the three canonical rule IDs:

| canonical ruleId / Python canonical_id | registry channel | binding.channel | calibration.channel |
|---|---|---|---|
| vpacc.airflow | vpacc.airflow | vpacc.airflow | vpacc.airflow |
| vpacc.zone-temperature | vpacc.zone-temperature | vpacc.zone-temperature | vpacc.zone-temperature |
| vpacc.reheat-differential | vpacc.reheat-differential | vpacc.reheat-differential | vpacc.reheat-differential |

No short alias or unrelated rule ID is admitted. Unknown selected IDs refuse
unknown_rule at /ruleId before params/binding/frame access. A known selected ID
with a mismatching binding/calibration identity follows the already adopted
owned-phase codes/pointers; this clarification changes no admission order.

Original source-only packet SHA256 remains
783a94a40585c59304947e36b76fb2ecdf51d37ae4b84a2c69c118263378962e.
Freeze this file and its manifest alongside that original packet in each candidate.
