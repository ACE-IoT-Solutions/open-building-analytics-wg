# OA-1 exact source aggregate contract v1 — metadata only

Profile `openfdd-minimum-oa-postgres-16b34032-v1`, rule `openfdd.oa-1`, output
`oba-openfdd-minimum-oa-aggregate-v1`, transport `oba-openfdd-minimum-oa-json-v1`.
All runtime/profile capabilities are unavailable. Schemas/registering examples
do not expose the private Python candidate or Rust cfg(test) module.

The approved isolated contract, diagnostic-v1/v2 history and independent frozen
source authority remain in docs/evidence/oa1-canonical-contract-draft-20261216.
Source is Open-FDD16b PostgreSQL OA-1, not assumed pandas/notebook equivalence.

Request/binding/columns/parameterization schemas describe one explicitly qualified
equipment, strict unique UTC microseconds and finite binary64-orNULL source cells.
Required roles must bind identity columns. Optional absence is explicit; a bound
missing column refuses while a present NULL remains NULL. Canonical and ordered
source-tuner adapters are separate. Depth96 includes root and ignored aliases,
ignoring quoted/escaped punctuation; namedNaN/Infinity always refuse while ordinary
1e400 in a discarded alias remains ignored. These semantic checks require native
validation; JSON Schema alone does not enforce all lengths, clocks or priorities.

Response has profileId/equipmentId/aggregate only. Aggregate is null for no group,
else original equipment_id and exact source decimal-string/null fault_hours,
covered_hours, active_hours, fault_pct. There are no sample/raw/confirmed fields.
Decimals are text, not rounded float hours. Source covered/active meaning is not
sensor completeness, and zero fault is not physical health/ventilation adequacy.

Diagnostic schema is a separate envelope with exact profileId/ruleId/error.
Error has code/path/message/sourceSqlState; sourceSqlState is null except source
arithmetic22003. Public arithmetic message is OBA-declared normalized explanation,
not an original PostgreSQL quote. Root review of signatures/error mapping precedes
production evaluator exposure. Original private/source error bytes stay intact.

Versioned aggregate capability/membership-v2 omit classifier/state fields.
Original v1 branches/card bytes remain readable under additive spec0.5.0.
The registry manifest says metadata_only; every global/profile capability is
not_implemented with null path. Fixed-six and SZ profiles are not extended.

The closed101manifest is75explicit singular original bindings plus26independent
branch controls;12are source arithmetic refusals. Component/transport controls
remain separate. Public refusals are explicitly OBA-declared diagnostic fixtures,
with original source SQLSTATE provenance, not candidate-generated answers.
The card stays draft. Independent agent review is not human/org endorsement.


Public equipmentId is nonempty and excludes decoded U+0000 because PostgreSQL text
cannot store it. This is not a global NUL filter for ignored alias/provenance data.
Five separate frozen contract controls document Unicode and escaped/raw JSON
behavior; they do not increase the101scientific membership. Private history is
preserved. See the public equipment-text amendment in docs/plans/.
