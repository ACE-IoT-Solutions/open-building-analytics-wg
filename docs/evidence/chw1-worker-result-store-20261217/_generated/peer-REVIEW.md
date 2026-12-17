# CHW result-store source review

CLEAR for the four source files pinned in receipt.json. I read all code and tests
against the native response/aggregate/diagnostic contracts and the accepted plan.
No reviewer execution; the reported six passing tests are Root evidence.

response.ts checks exact outer/aggregate/error keys, correct profile/rule identity,
all five source aggregate fields with full decimal-string matching, nullability,
nonempty physical IDs and no NUL identities. It preserves independent source IDs
and requires batch aggregate.equipment_id to equal sourceEquipmentId. It keeps
sqlState22003 mandatory only for source_execution_error. No numeric conversion,
request JSON parsing, unit conversion or scientific calculation appears.

The worker-side owner retains the full original native JSON and full parsed graph
with disclosed memory cost. It copies retained/exported byte requests and returns
structured clones of snapshots/windows; mutations cannot alter stored output.
Bound-null, empty batch and complete refusal have different modes. Bound pages
synthesize only the presentation group wrapper, retaining exact physical/source
IDs and native five-field aggregate. Native group order and decimal lexemes stay
unchanged. A window returns at most200 groups; safe integer/nonnegative/-0 rules
are explicit, and export returns complete original request/result independently.

New retain releases old state before parsing. Invalid windows, stale tokens and
export errors release the current owner, including a newer result; tokens advance
per session. Native refusal stays an atomic complete exportable envelope with no
successful group prefix. The source has no worker/WASM import or UI lifecycle yet,
so actual preflight, sequencing, route/availability ownership and paint behavior
remain future integration proofs.

Tests meaningfully cover all66 literal expected envelope shapes,403 synthetic
presentation groups across every page, immutable copies, exact exports, stale
invalidation, all three empty/refusal modes and malformed atomic rejection.
They are output/store regressions, not new native/scientific conformance cases.
This review establishes no capacity, timing or compiled artifact qualification.
