# Schedule and runtime: source contract before native candidates

Scope: exact inventory IDs **SCHED-1, SCHED-247, SCHED-MOTOR-OFFHRS, SHORT-CYCLE**.
This is the four-rule schedule/runtime batch in C3, chosen because the pinned intake contains
all four full SQL templates, compute functions, registry, roles and tuner witnesses. These
rules share runtime inputs; they deliberately do not share one missingness or proof algorithm.
They are educational reference screening logic, not commissioned controls.

This packet proposes the named **openfdd-schedule-runtime-pg17.12-source-v1** profile:
PostgreSQL 17.12 executing the original SELECT at upstream commit
`16b34032255f76fc4ff527c094c1b63f6f7085bd`, with its pinned numeric literal route and
source operand types. The source intake author commit `e75c9d7b` is not an upstream pin.
No native implementation, SQL query, upstream import, renderer invocation or oracle was run.
No public card, capability, registry, inventory count or conformance status changes here.

Read [contract.md](contract.md), [semantics.md](semantics.md),
[differences.md](differences.md), [handcase-plan.md](handcase-plan.md) and
[hand-freeze.json](hand-freeze.json) together. The freeze contains original hand arithmetic
for seven required vector kinds per rule; it is a pre-candidate review artifact, not admitted
goldens or independently reviewed conformance coverage. `parameters/*.json` preserves exact
registry parameters, renderer controls, units, role sets and equipment kinds separately.
[source-manifest.json](source-manifest.json) identifies exact source bytes; old intake pins
and source witnesses are unchanged. Supplemental original MIT witnesses close the elapsed
helper and run-proof declaration paths. The SQL comment's
`sql/analytics/zone_satisfied_fraction.sql` does not exist at the pinned commit; it cannot be
used as a derivation witness. Caller-supplied zone satisfaction requires reviewed provenance.

The inherited [intake](../openfdd-remaining-source-intake-20261215/README.md) remains historical
and its 62-entry count remains unchanged. Root's later RESET/TRIM admission is outside this
branch. This work advances preparation for [C3](../../plans/02-rule-catalog.md#c3--open-fdd-catalog)
and [PY3/SQL3](../../plans/04-python-rust-sql.md), not their completion.
Original source retains its [MIT license](../openfdd-remaining-source-intake-20261215/upstream/LICENSE).
Original explanatory prose and hand arithmetic here are CC BY 4.0; no ASHRAE text is copied.

Before candidate work, an independent reviewer must check each frozen arithmetic case and
its sensor placement/aggregation assumptions, then expand the boundary/failure controls in
handcase-plan.md into fixed bytes and hash them. Only after that may a read-only owned
PostgreSQL 17.12 SELECT comparison run. Preserve its outputs, source errors and pandas
exceptions as comparison evidence; never overwrite a hand expectation from a result.
Native candidates must subsequently pass the real lint, types, tests and conformance for
each language touched. Source disagreement is recorded per rule, not resolved by averaging.
No additional user policy decision is needed; remaining work is technical review and evidence.

Validation is source-only: verify hashes against the pinned Git object, run the inherited
intake audit, check JSON syntax, authored file lengths and whitespace. Saved receipt lives at
`/tmp/oba-openfdd-next-source-contract-proof-20261215/receipt.json` outside tracked evidence.
