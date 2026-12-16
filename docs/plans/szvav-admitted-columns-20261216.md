# Request-owned admitted column arrays: source checkpoint

Base dfc0a203; native scientific runtime is unchanged a90/bd88. This source-only
experiment follows saved profile evidence of role_number→Value string indexing→
memcmp, not a speed claim. No build, evaluation, WASM or timing has run.

After ALL original admission checks, move each already-admitted columns array out
of the owned document into a request-local vector. No cell is converted, copied or
reordered. Resolve the existing role→column names to optional vector indices once.
The owned binding, timestamps and equipment fields remain in the document. No
unsafe/self-reference or cache across requests is introduced. Vector capacity and
arrays live only until this Request is dropped. Every array remains owned once;
only small names/role indices are newly allocated. The transient column-name index
is discarded after resolution.

Absent roles have no role-map entry; bound missing columns retain an explicit None;
present null cells remain Value::Null. Cell reads return the original Value by
reference, including bool/string/numeric lexical kind and signed zero. Missing or
out-of-range reads retain serde Value's null fallback. The original role map remains
for installed-command presence. State accesses switch only their storage accessor;
all filters, arithmetic, comparisons, branch order and reasons remain unchanged.
Historical reference files, fold/predicate/bank/clock/schema and error checks are
untouched. Original duplicate-column-role refusal remains before extraction; helper
alias controls additionally ensure equal indices never duplicate an array.

The new helper's unexecuted test covers special literal column names __proto__ and
constructor, alias slots, missing role versus missing column, null/out-of-range,
negative zero and integer-versus-float kinds. Root source review is required before
any compilation/evaluation. Later authorization would require meaningful admission
priority/refusal controls, full tests and frozen 253+24+36 exact-byte parity before
any separate WASM qualification or timing proposal.
