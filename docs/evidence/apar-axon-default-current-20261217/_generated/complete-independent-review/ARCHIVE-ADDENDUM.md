# Corrected default portable custody

CLEAR: independently streamed all38,974 regular payload members plus embedded
manifest in apar-axon-default-current-proof.tar.gz. Every member is safe, unique,
regular and matches declared SHA256/size/mode; payload110,962,381bytes. External and
embedded manifest bytes agree at ab219fece45084a20a7eb1be13339319e5cf7d843f8f72626f6d3e1d086aa340.
Compressed archive is12,839,011bytes, SHA256
110078185aa96313d7766863225d198ea5a13ab1f50b1deec7d25d64adbf6111.
First-sparse, current-closed and peer namespaces remain distinct. This adds portable
custody to CURRENT-REVIEW.md; it does not repeat or extend scientific execution.

The initial independent checker assumed list-form manifest members and raised
TypeError before streaming any archive content. Original script/log are retained;
the corrected dict-form checker validates actual manifest structure and all member
modes as well. No archive, source, expected result or native execution changed.
archive_check.py, archive-dict-format.log and archive-receipt.json record success.
No extraction, evaluator, rebuild, replay or Root write occurred.
