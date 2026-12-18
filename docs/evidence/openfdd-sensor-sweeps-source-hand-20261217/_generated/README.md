# Next pinned OpenFDD batch: four sensor sweeps

This is an unexecuted source and hand-arithmetic proposal for SV-RANGE,
SV-FLATLINE, SV-SPIKE and SV-STALE. It changes no implementation, card,
capability, schema, expected corpus or report.

`missing51.json` independently subtracts the 38 actual OpenFDD cards in Root
76d84ce9 from the original 89-rule registry at
16b34032255f76fc4ff527c094c1b63f6f7085bd. It records all 51 remaining IDs.
The older primary card inventory was deliberately not used. FC13 maps to
FC13-SAT-HIGH; SV-SLEW is an alias, not a new registry identity.

The four sweeps share role/quantity qualification, elapsed sensor holds and
per-series evidence. SV-RATE is deferred because its location/context-aware
rate policy needs a separate contract. The selected four have BOTH actual
pandas cookbook registrations and PostgreSQL queries. Registry
`pandas_function: null` is not an absence witness.

Read CONTRACT.md for proposed separate pandas and PostgreSQL profile identities,
source domains, exact policy differences and the unresolved public boundary.
Read HAND-WORKSHEET.md for the 28 seven-kind literal science projections.
Those are not complete public envelopes or admitted conformance vectors.

## Source and first-draft custody

`source-pins.json` identifies 31 selected immutable Git blobs copied under
`upstream/`. This is an intake source witness, not a complete runnable upstream
package/dependency closure; a future oracle needs its own complete closure.
No network download, upstream import, dataframe operation, SQL rendering,
database, evaluator, native build or candidate call occurred. Git objects were
read from /tmp/oba-openfdd-source: its working tree is sparse. A similarly named
/tmp/oba-openfdd-source-16b34032 actually points at a different commit and was
not used as authority. Initial sparse-path discovery and a nonexistent
quality/__init__.py lookup were setup errors; the actual quality.py is pinned.

`hand28-first-source-draft.json` and both first assemblers are preserved. The
first draft supplied a common parameter bundle containing retired controls.
Before any execution, only that framing was repaired to the exact accepted
per-rule tuning keys and explicit fixed constants. Every expected science
object and all clock/value/proof arrays remain semantically identical; the JSON
file itself changed framing and has separately frozen old/new hashes.
`verify_framing.py` records and checks this exact correction. It never imports
upstream code or computes fault outputs. The old assemblers are historical
first drafts and must not be used to overwrite the corrected frozen packet.

`audit.py` performs only Git/blob, membership, framing and literal consistency
checks. Its receipt is source metadata evidence, not scientific execution or
independent peer review. Upstream files are preserved historical source
witnesses; their original long files are intentionally not rewritten to meet
an authored-source length rule. No archive/compression was made during the
Root browser quiet window.

## Required next review and gates

1. Root reviews the source policies and literal hand worksheets; an independent
   reviewer checks the 28 projections before any oracle/candidate call.
2. Define complete public request/result/diagnostic/error contracts and literal
   adapters, with explicit clock, duplicates, carrier, missing-proof, units,
   multi-series and override boundaries. Full envelopes require justified
   expectations, not candidate-derived fields.
3. Freeze additional policy-divergence and mixed-domain controls. In particular:
   all-missing declared STALE versus pandas missing-role skip; two disjoint
   role fault intervals (MAX versus union); high-precision overrides versus
   SQL six-decimal rendering; proof as-of boundary and missing versus OFF;
   empty/duplicate/nonfinite/unit/clock/priority behavior.
4. Any future source oracle requires a separate GO and the exact immutable
   original upstream, never an OBA evaluator generating expected values.
   Native implementations, installed/default/physical gates and reports follow
   only after the contract is approved. No current availability is promoted.

These are educational reference screening rules, not commissioned controls or
field fault labels. Existing implementation/report work and the original R97
qualification remain separate from this proposal.

Two first metadata-check failures are retained: the framing checker initially
forgot the added flatline explanation and then the outer draftCorrection note.
Both were verifier scope assumptions, not source/science mismatches; corrected
checks preserve every original expected object. No numerical calls occurred.
