# Production SQL authority portability repair

The Pages build stopped while preparing the VPACC wheel: the primitive origin commit
`8dd295d5d9f4fd533820be28bebe149ce6a5123c` was available through the developer checkout's
object database but was not part of published deployment history. Full checkout depth
cannot retrieve an unpublished commit. The preceding APAR repair exposed the same issue
with its original authority commit; local successful builds had hidden both dependencies.

VPACC production now reads its six primitive files from the published immutable snapshot
`cf7b67e80938a7cc7fde54a1bb944213ca13bf97`, already used by AIRCx. All six files were
compared byte-for-byte against the original origin and current source, including both SQL
engines and the primitive README. Their bytes and original origin labels are unchanged.
The separate `primitiveWitnessCommit` records the retrieval snapshot and is required by
the installed-artifact gate. Production still rejects any current/source primitive mismatch.
The historical default/private artifact paths retain their original source selection.

The four production builders were audited: APAR uses the committed, fully hash-pinned
authority closure; VPACC uses its published registry/card authority and primitive witness;
AIRCx uses its published authority; Source SQL uses the selected committed projection.
No primitive, rule card, vector or expected value changes in this repair.

Validation before hosted retry:

- 19 artifact-production and VPACC metadata tests pass, including missing-local-origin
  positive cases and altered authority/primitive negative cases.
- Ruff, formatting and focused Python type checks pass.
- An independent clone of the deployment candidate, with no alternates or hard links to
  the original object database, is used to build/install all four production distributions.
  The two local-only origin commits must be absent in that clone. Its actual build and
  installed-runner results are retained alongside the release validation logs.

The full lint/cards/tests/conformance/web/browser Pages gate remains required.

## Incremental engine selection

Run 50715595746 passed packaging and 11,954 Python/PostgreSQL tests (23 skips),
followed by Rust checks. Native conformance then exposed a separate mismatch:
the all-catalogue SQL runner omits PostgreSQL-only contracts on DuckDB, while
the incremental runner selected each such contract individually and received the
correct direct-CLI `unsupported_engine` refusal instead of an assessment.

Engine qualification now shares the matrix's required-engine policy: 76 portable
SQL rules are selected for DuckDB and all 97 active SQL rules for PostgreSQL.
Excluded PostgreSQL-only contracts are still metadata-validated. Direct unsupported
CLI requests still refuse, and no passing row is synthesized for an unsupported
engine. Portable rules still require evidence from both engines.

The workflow verifies SQL portability immediately after artifact installation with
artifact variables scoped to that subprocess. Missing-artifact unit controls retain
their original environment. The later complete conformance gate validates and reuses
current evidence under the existing content/runtime checks. This catches selection
regressions before the long unit suite without removing any qualification gate.

## PostgreSQL qualification locale

Run 50722754971 passed all four production artifact builds, 76 DuckDB rules and
the PostgreSQL AIRCx/APAR/G36/fixed-AHU batches. The first Source SQL child then
exited without a report. Its stderr was hidden by the bridge and its raw case
directory was removed with the enclosing temporary campaign.

The hosted service log records PostgreSQL 17.12 initialized with `en_US.utf8`.
The unchanged Source SQL runtime guard requires exactly PostgreSQL 17.12,
UTF-8 encoding, and `C` character classification and collation. A real local
PostgreSQL 17.12 cluster with separate `en_US.UTF-8` and `C` databases reproduced
the refusal on the former and matched the first economizer case's independent
expected output on the latter, using the same installed production artifact.

The deployment service now pins `postgres:17.12` and initializes with
`--encoding=UTF8 --locale=C`. Portability verification invokes the evaluator's
existing runtime guard before either engine campaign; a dedicated workflow step
also runs this check before packaging. Runtime requirements are unchanged.
Failed Source SQL children now expose bounded stderr with the full DSN redacted;
CI copies their case diagnostics outside the temporary campaign and uploads them
even on failure. Successful observations and expected values are unchanged.

Validation: 57 focused bridge/environment/preflight/incremental/engine-selection
tests pass, including failure retention after campaign deletion and DSN redaction.
The real two-locale database reproduction passed. Full source lint/types/cards
and the hosted release gate remain part of the repair verification.
