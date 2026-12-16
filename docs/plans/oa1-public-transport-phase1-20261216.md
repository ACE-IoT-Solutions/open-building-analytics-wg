# OA-1 public transport phase1 contract for review

Metadata/card/schema/corpus only; all profiles and global language capabilities
remain unavailable. No evaluator fence, public export, runner or UI has moved.
This records the concrete proposed API/error contract before Root approval of
production exposure. It does not relabel private errors as released diagnostics.

Recommend Python module `open_building_analytics.minimum_oa` with:

```python
def preflight(rule_id: str = "openfdd.oa-1") -> None: ...
def evaluate_exact(raw_json: str | bytes, *, rule_id: str = "openfdd.oa-1") -> dict: ...
```

preflight first validates the fixed named OA physical compiled card/profile/path/
authority/manifest/capability, before looking up the caller selector or payload.
If unavailable, even a bad selector returns profile_unavailable without payload
access. Only after availability succeeds is the exact caller selector checked
(rule_identity); raw decode follows. No generic unknown-selector lookup selects
a different profile or touches payload. Default unavailable raises MinimumOaError with the declared
public envelope. evaluate_exact returns the reviewed aggregate envelope or raises
that typed error; it never accepts a decoded mapping or returns partial output.
No package-root alias or generic CSV dispatch is added without separate review.

Recommend Rust module `oba_rules::minimum_oa` with:

```rust
pub fn preflight(rule_id: &str) -> Result<(), MinimumOaError>;
pub fn evaluate_raw(rule_id: &str, raw_json: &[u8]) -> Result<AggregateEnvelope, MinimumOaError>;
```

Rust error is serializable to the exact diagnostic envelope; UTF-8 is strict.
A text convenience wrapper can borrow as_bytes without parse/reencode. Promotion
from cfg(test) is a reviewed production change after this contract is accepted.
Future CLI/JSONL/WASM wrappers use these native gates, never private fixture
admission descriptors. No signature promises a state/row/plot/streaming interface.

Success is precisely profileId/equipmentId/aggregate as response.schema.json;
aggregate is null or the five original columns, with exact text/null numerics.
JSON object ordering is not a normative outer wire guarantee. Exact native exports
later retain the original serialized native response, not a JS reserialization.

Public refusal shape, fixed before production implementation:

```json
{
  "profileId": "openfdd-minimum-oa-postgres-16b34032-v1",
  "ruleId": "openfdd.oa-1",
  "error": {
    "code": "profile_unavailable",
    "path": "",
    "message": "OA-1 profile is unavailable.",
    "sourceSqlState": null
  }
}
```

The identities identify the selected named contract, not an echo of an untrusted
unknown selector. Equipment is excluded, so early refusal requires no payload
peek. A public availability gate maps the old private candidate_unavailable to
profile_unavailable explicitly; private history remains unchanged.

After availability/selector, retain strict JSON→identity/binding→clock→columns→
parameter adapter→source arithmetic priority. Private source messages may become
canonical generic explanations except source-tuner errors, which retain exact
original renderer messages/order. No false claim of original PG error-envelope
bytes is made. JSON paths identify canonical admission members only; source
arithmetic has empty path and no guessed row/SQL position.

For source_execution_error, the public schema fixes message
`Source float8 arithmetic is not representable.`, empty path and sourceSqlState
`22003`. This deliberately normalizes overflow/underflow explanations across
languages. It is original OBA contract text, not an oracle-generated scientific
value or original PG quote. Twelve source-refusal fixtures carry their unchanged
hand/source SQLSTATE attribution plus this declared canonical envelope. Other
error codes carry null sourceSqlState. No unreachable22012route is newly admitted.

Finite/signed-zero interpretation and ignored legacy1e400 follow the explicit
source adapter. The native source-format controls precede implementation; do not
replace their typed/literal route with arbitrary float display. Depth96 is a
shared lexical resource boundary, including discarded data; duplicate decoded
keys at every depth and invalid Unicode always refuse first.

Concrete schema changes use separately versioned capability/membership-v2 and
spec0.5.0, reading original0.2/0.3/0.4cards unchanged. V1 classifier/state records
remain structurally identical; v2 aggregate records reject those cross-contract
fields. Membership is closed101unique (ruleId,caseId), linked to current exact raw
assets/authority. Registry says metadata_only; six global/profile records stay
not_implemented/path:null. The read-only schema stage cannot qualify a language.

Public production implementation is blocked on Root's review of these signatures,
error shape/message mapping and exact schema/card diff. Actual installed SDK and
WASM/runner/browser proof is later; no private receipt is reused as such evidence.


Public equipment-text amendment: decoded U+0000 is refused only in binding.equipmentId
(binding, /binding/equipmentId); raw literal NUL in JSON remains strict_json.
Valid Unicode identity is retained, while ignored alias/provenance NUL is not
newly globally filtered. See oa1-public-equipment-text-amendment-20261216.md;
private history and all101science bodies remain unchanged.
