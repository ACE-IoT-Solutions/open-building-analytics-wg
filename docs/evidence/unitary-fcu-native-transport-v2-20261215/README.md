# FCU native transport pre-author amendment v2

Independent review blocked the original05e85be8 author handoff on two transport
ambiguities: qualified station geometry and optional equipment-history admission
ordering. Its exact report is preserved under `_generated`. No native candidate
had started. This additive amendment resolves those ambiguities without changing
existing source, science, registry, schema, capability or detector expectations.

The amendment identifies geometry strings as distinct physical station-witness
identifiers attesting fixed R/S measurements, not dynamic column names. It ties
FC4 to the cooling path and FC5 to heating; outside-pair fan correction is zero,
inside-pair correction equals commissioned nominal rise, including commissioned
zero. Existing comparator/correction signs and later effective-parameter agreement
are unchanged. These are explicitly original transport qualification decisions.

Optional equipment_id remains optional. All shape/length and original clock checks
precede its exact-string identity scan; parameters/windows still precede shapes.
The scan precedes structural omission and required predicate columns. A mismatch
uses invalid_configuration, the first /columns/equipment_id/row pointer and the
fixed non-echoing message in the amendment error policy. No inference or coercion.

Thirty-one additional hand controls specify these admission/refusal facts and
combined-invalid precedence. They contain no detector outputs. Five schemas and
seven admitted shape controls pass schema checks. All15 old ordered error entries
are unchanged, with the new history group inserted after clock. This is not31
runtime passes or native conformance evidence.

The new16-member source-only archive preserves all13 original packet members
byte-for-byte and adds only amendment prose, error policy and the new allowlist.
Both original45 controls and their packet/custody remain untouched. Both old/new
transport control answers are excluded from the author handoff. The latest
manifest supersedes the original allowlist, and amendment prose supersedes only
the two clarified v1 clauses. The archive is lossless with exact member/hash checks.

`receipt.json` pins both versions. No existing tracked file is changed. Independent
peer re-review is still required before blind Python and Rust authoring.
