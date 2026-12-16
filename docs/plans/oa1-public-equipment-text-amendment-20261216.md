# OA-1 public equipment identity text amendment

Public-only pre-production amendment; private Python/Rust history and all101
scientific request/expected bodies remain unchanged. PostgreSQL17 character types
cannot store a zero-code character, independent of database encoding; see
[official §8.3](https://www.postgresql.org/docs/17/datatype-character.html), accessed
2026-12-16. OA-1's source equipment_id is text, so a decoded U+0000 equipment
identity cannot truthfully be echoed as a source text value.

The public binding requires a nonempty equipmentId without U+0000. Valid escaped
JSON containing an equipment NUL refuses binding at /binding/equipmentId after
availability/selector/strict JSON, before clocks/columns/parameters/arithmetic.
Its declared public message is `Equipment identity must be nonempty text without NUL.`
The sourceSQLState is null; this is a canonical admission refusal from the source
type domain, not a dynamically observed PG error or a source arithmetic verdict.
A literal unescaped NUL inside JSON remains strict_json, not a binding refusal.

This is not a global NUL filter. An ignored legacy alias containing NUL remains
ignored when a valid new key wins; provenance text is not the source equipment_id
column and is not newly rejected. Valid Unicode equipment text is admitted under
the explicit UTF-8 contract and retained exactly. Scientific numeric fields are
copied from the original healthy oracle in the identity-only Unicode control;
only the explicitly bound output identity changes. No detector is used to author
these expected fields and no source execution is needed for this documented type
constraint.

Five independently declared controls freeze the escaped/literal distinction,
valid Unicode identity, ignored alias and provenance behavior before production
implementation. They remain outside the101scientific manifest, in the separate
public contract-control packet. No public runtime becomes available through this
amendment. The old private validators/receipts intentionally remain historical.

Immutable witness: [pinned SGML source record](../evidence/oa1-pg-text-type-witness-20261216/witness.json),
PostgreSQL REL_17_12 commit702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85,
datatype.sgml line1277; full source SHA256
5bb18e295745da6d8dc8d3b85a6b97d4bb8c3ad313f23489b6938f7cf2ae31d2.
The attributed exact excerpt and its own hash are retained separately.
