# Governing source boundary — no uncased observations yet

All paths are relative to Root e90fceeee855bf322dc57652f16b17711cae3adf. Current originals
remain byte-pinned in SOURCE-PINS.json. Uncased recipes are lexical single-token edits of
original occupancy-bad-numeric, with every outside token/numeric spelling preserved.

## Declared wire and message policy

- docs/evidence/openfdd-schedule-runtime-source-contract-20261215/contract.md request strings:
  equipment id/kind/siteId/bindingWitness are nonempty; occupancy permits STRING/NUMBER/null.
  There is no explicit NUL/lone-surrogate/string-scalar clause. The source materialization is
  TEXT equipment/occupancy; no opaque codepoint carrier is declared there.
- Frozen ingress-addendum.md specifies strict JSON and refusal phase order, not a new Unicode
  scalar/depth limit. number-token-policy-v3.md keeps occupancy STRING distinct from NUMBER.
- packages/python/src/open_building_analytics/schedule_runtime/protocol/message-policy-v2.json
  equipment.id/site/binding conditions are absent/nonstring/empty. cell.occupancy is a JSON-kind
  rule; json.syntax names strict-JSON decoding. None explicitly bans embedded NUL or escapes
  denoting a lone surrogate. These source gaps require an explicit decision, not analogy.

## Original PG observer path versus native-port behavior

- pg17-qualification/observe.py (under the source-contract namespace)157–166 creates
  equipment_id TEXT and occupancy_status TEXT.170 sends request.equipment.id.175–187 preserves
  strings and decimal text, then executemany INSERTs explicit %s::text/%s::float8 values.
- That INSERT is outside query()40–54, which catches psycopg.Error only around its statement.
  Therefore a client-encoding/TEXT insertion failure can precede the original detector SELECT
  and never yield its summary/trace. Capture the actual exception stage/class/SQLSTATE if a
  new source supplemental probe is authorized; do not invent its envelope from a candidate.
- siteId/bindingWitness are validated logical request metadata but not materialized in history;
  their altered code units do not change the original typed SQL input relation or renderer.
- Pinned upstream postgres_helpers.sql3–10 accepts TEXT and catches invalid_text_representation
  and numeric_value_out_of_range only around trim(value)::float8. It cannot rescue a string
  rejected before TEXT materialization. PostgreSQL17 documentation confirms TEXT cannot hold NUL.
- Current native Python pg_scalars.py29 first uses strict text.encode('utf-8'), so a lone
  surrogate raises before C strtod;30–31 returns None explicitly for embedded NUL. Neither is
  a new original-PostgreSQL observation. For equipment identity the Python native evaluator
  echoes a string without PG insertion, so opaque identity acceptance is a port/transport
  extension and is not observed source parity merely because the scientific math is unchanged.

## Candidate proposal versus evidence

The external binary/codepoint occupancy carrier and host-only identity echo are source-only
proposals. Their ability to execute math does NOT establish source parity for labels the
original observer cannot materialize. The13 prefrozen recipes distinguish equipment identity,
opaque site/witness, occupancy, valid paired Unicode and literal backslash-u text. They record
source-code hypotheses and null observed/candidate results; original525 goldens stay untouched.
No Source supplemental, evaluator, driver, database or candidate call has been made.
