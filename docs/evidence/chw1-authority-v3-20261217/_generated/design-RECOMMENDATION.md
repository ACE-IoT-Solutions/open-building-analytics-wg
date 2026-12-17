# CHW global-card-schema coupling: source-only recommendation

Prefer a one-time authority-v3 move of the existing global card-schema member to
its exact immutable historical witness. Keep current authoring validation separate.
This is simpler and more faithful than introducing a generic JSON-Schema projection
for a document that the native evaluator does not interpret. No edits or calls
have been made; v3 is a proposal requiring Root review and fresh artifact proof.

## What the code actually depends on

`prepare_resources.py` explicitly adds spec/rule-card.schema.json to the authority.
Current `recut.resources` reads that live path and demands the old/new reviewed full
hash. The Python gate only hashes the member; Rust's generated resource hash map
likewise does not evaluate it. Both gates already require the exact qualified card,
profile manifest/reference/case IDs, all CHW-specific source/input/response/case/role
resources and native helpers. Separate `validate.py:25` invokes the CURRENT global
rule-card validator and follows it with closed CHW metadata/source/membership checks.

Current authority-v2 has933 unique members. Exactly one is the global schema with
SHAd419186d959312bcdbd6c86923f5c6adf7cbdd6de46f8c050825265f8f85196d.
The existing tracked witness has exactly the same70,524 bytes and hash:
`docs/evidence/joint-r17-apar-schema-chw-recut-20261217/_generated/witnesses/rule-card-proposed.json`.
That witness path is not currently in the933 index, so a single rename preserves
933 distinct entries. The other932 member paths/hashes/bytes can remain exact.
All66 requests/expected bodies, scientific sources, adapters, original hand facts,
old v1/v2 contracts/artifacts and full933 historical tamper evidence remain untouched.

## Precise proposed v3 boundary

1. Preserve the exact authority-v2 index/contract and full prior proof. Generate a
   separately versioned v3 from their literal hashes, never from an unknown current
   document. Move only the one member path above; keep its d419 content hash.
   Record originalPath and historicalAuthoringSchemaRef explicitly in the contract/
   migration ledger. Existing scientific profile/authority identities, qualified
   card/manifest/reference/case membership and source/expected bytes do not change.
2. Update only the necessary native contract SHA anchors/resource assembly and exact
   migration tooling. Version dispatch must recognize exact reviewed v1/v2/v3
   preimages and reject unknown ones; avoid a generic 'anything new is compatible'
   branch. Historical snapshot writers stay refused. Read/hash the actual physical
   witness when packaging, not a fabricated hash copied from an index.
3. Do not store old schema bytes under the live spec/rule-card.schema.json label or
   add a fallback alias. In the v3 CHW authority it is historical authoring evidence,
   not permanently live scientific input. A whole SDK may independently contain the
   actual current global schema for catalog tooling; those are distinct roles.
4. Keep every relevant CHW gate strict: exact card, profile/registry binding,
   implementation paths, full66 membership/assets, local request/response/diagnostic/
   case schemas, canonical role mapping, source math and importable/compiled helper
   bytes. Missing/modified historical witness is still a native preaccess refusal.
   Unrelated new language capabilities in other cards cannot alter these identities.
5. Current validate_cards/CHW validation continues to run against the actual global
   schema, with the CHW branch/reverse-profile guards intact. A global authoring
   change is NOT silently approved by v3. Relevant schema changes still require
   review and current authoring/publication checks; any resulting CHW card/profile/
   input contract change requires a new native contract and qualification. A schema
   change that makes the exact CHW card invalid blocks catalog/CI publication even
   though a previously shipped immutable native artifact remains historical proof.
6. Existing historical schema-custody helpers remain strict. R6's one reviewed
   capability alternative may need its own exact inverse/preimage accommodation,
   composed with before_joint_schema, rather than weakening unknown full-document
   changes. This is independent of moving the native CHW witness dependency.

This intentionally changes ONE dependency's classification. It does not de-scope
live CHW schemas, relax tamper detection on the other932, or claim that every future
shared-file change is irrelevant. Other broad dependencies such as the role catalog
remain as they are; generalizing those is separate work.

## Why not the alternatives now

An exact additive metadata recut is sound and minimally surprising for v2, but it
continues to make every unrelated capability addition a native authority change.
It preserves the undesirable recurring cost rather than clarifying the boundary.

A semantic projection could be sound if the global schema were actually part of
the native runtime contract. It must pin ALL shared structural constraints, CHW
branches and routing selectors, reverse profile/path guards, transitively reachable
refs and relevant global allOf restrictions. Merely retaining one then block or
validating today's single card is insufficient: wrong-ID/profile/branch and future
negative cases matter. JSON Schema oneOf/evaluated-property/ref semantics make a
generic branch-pruner risky; unknown shapes/keywords must fail closed. A dedicated
versioned CHW schema shared by runtime and catalog would be a larger reviewed
refactor, unnecessary for the current hash-only authoring-witness dependency.

## Acceptance before any currentness/admission credit

- Independent source/data check: v2→v3 is one exact path rename with identical bytes,
  all other932 exact, full933 identity closure and original66 request/expected hashes
  preserved. Keep old proof and label historical versus new artifact/source epochs.
- Meaningful negatives: mutate/miss the new historical witness and relevant CHW card,
  profile/member, local schema and helper resources; refuse before caller/file/DSN.
  Verify bundle authority cannot borrow a repository/symlink/fallback resource. Check
  unknown migration preimages and snapshot writers remain rejected.
- Prove a reviewed unrelated R6 capability-schema delta no longer prevents CHW
  resource assembly/native availability, while actual current card validation and
  CHW-specific field/branch mutations still fail at their intended gates. Do not
  describe global schema as native-pinned after intentionally reclassifying it.
- Build/install/extract actual new contract artifacts and run complete frozen66
  public qualification on Python/Rust (including current error/ownership/preaccess
  obligations). No math/expected changes. Root sets exact artifact/route count.
- Prior full933 tamper/science proof stays historical. Fresh933 resource-byte closure
  and focused changed-boundary controls are new evidence; do not claim933 new
  numerical/tamper executions if not performed. Reports whose provenance changes
  still need actual producer refresh; never restamp their old digests. This avoids
  repeated full933 artifact recuts, not required current reporting/CI checks.
