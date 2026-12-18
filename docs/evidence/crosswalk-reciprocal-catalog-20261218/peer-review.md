# Reciprocal crosswalk metadata — SOURCE CLEAR

Read-only review of the four authored Python/test diffs at Root0ceb327f7.
No project helper, evaluator, test, build or scientific call was imported/run.
Exact diff, source snapshots and SHA/length/mode pins are preserved here.

`related_card_ids` retains authored card order, adds only externalVariant IDs
already present in the supplied actual catalog and deduplicates stably.
`resolve_crosswalk` still rejects unknown authored internal cards and duplicate
catalog identities before deriving links. It uses actual card presence rather
than implementation/editorial status, supplies exact title/status details and
leaves unregistered variants external. `build_catalog` applies the same relation
to per-card faultIdeas, so the browse and rule-page views agree. Raw authored
crosswalk bytes, differences and OCL mappings remain unchanged; this introduces
no rule equivalence, standards, engine, implementation or verification credit.

Independent data-only reading of the existing generated assets verifies all35
derived crosswalk rows and all121 catalog faultIdea memberships. Exactly four
new registered associations appear: openfdd.fc1/fc2/fc3/fc4. The unregistered
openfdd.sv-flatline reference stays unavailable/external with null card metadata.
Derived cardDetails preserve actual titles/statuses and registered ordering.
The existing RuleVariants component filters self-links from its reciprocal list;
authored upstream differences and explicit OCL comparison-card attribution stay
visible and unchanged. Both raw crosswalk files remain byte-equal to currentHEAD.

The focused tests meaningfully cover a present draft variant, untouched authored
source, unknown/duplicate internal-card rejection, unavailable external metadata
and browse discovery through an authored physical fault idea. Root reports29
metadata tests plus4TS facets/types/Ruff pass; this reviewer did not rerun them.
No blocker found in this bounded metadata change. Other concurrently generated
portal/report updates and whole conformance freshness are outside this review.
