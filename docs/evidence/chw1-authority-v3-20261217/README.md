# CHW historical authoring-schema witness, authority v3

This source-only migration renames one authority member from the live
`spec/rule-card.schema.json` path to its existing immutable d419 historical witness:
`docs/evidence/joint-r17-apar-schema-chw-recut-20261217/_generated/witnesses/rule-card-proposed.json`.
The witness bytes are unchanged. The other 932 member paths and hashes, all 66 independent
case identities and complete requests/expectations, native calculations, card/profile records,
and original v1/v2 qualification evidence remain unchanged.

The global schema is authoring validation, not native scientific input: the native gates hash
its member bytes but do not interpret its contents. `validate()` still validates the actual
current CHW card against the live global schema before resource assembly. This change does
not permit unknown CHW cards, relevant request/response schema changes, helper changes, role
catalog changes, or missing/changed historical witnesses. It does not project arbitrary new
schema documents onto old bytes or silently serve old bytes under the live path.

## Exact identities

| Item | SHA256 |
|---|---|
| Frozen v2 contract | `73103ee110446cf3bad8d1e0a884b9b32adc477484e3936827e33adb6a1db448` |
| Frozen v2 index | `61da248dff929434f12358fc6d4e712482214c24079bdbd2087ef8a332b2195a` |
| Historical schema witness | `d419186d959312bcdbd6c86923f5c6adf7cbdd6de46f8c050825265f8f85196d` |
| V3 contract | `6eb3d0996c5a070e9ca827eaf7897676ae481882baa6173b62b0bd126880a41b` |
| V3 index | `84ff775512bf7c96cd0955f70cf23f3c1bc797a19bddd3f2a74c0fbb3c11b2f2` |

The v3 contract changes only its version/index hash and explicit historical-authoring-schema
reference. `_generated/v2` preserves exact preimages; `_generated/v3` preserves proposed outputs.
Both native snapshot pairs and six literal contract anchors are updated. Rust bundle generation
moves only the same witness bytes and updates its manifest. The two additional conformance
provenance paths bind the migration and historical recut tooling to future actual reports.
No report is refreshed or restamped here.

`authority_v3.py` derives only the exact literal v2 pair and verifies every actual v3 member.
Resource assembly preserves original qualified metadata blueprints. Historical v1/v2 preparation
remains available through exact contract dispatch; unknown contracts fail closed. The historical
snapshot writer cannot overwrite a registered v2/v3 contract. Newly introduced witness symlinks
are refused without changing the treatment of the other 932 resources.

## Source validation and first observations

Metadata-only tests cover exact inverse migration, actual 933-file assembly, missing/changed/
symlink witness, relevant helper/request-schema/case mutation, frozen-preimage drift, live schema
rejection, native-pair drift/unknown version, writer refusal, and historical v1/v2 compatibility.
The final focused run passed 25 tests. No scientific evaluator or Rust native build,
public API, SQL backend, browser, or performance run was performed.
The official type-check helper invokes `uv run`, which automatically rebuilt/reinstalled the
local editable Python package before Pyrefly. This incidental editable-build observation is
retained; no extracted/installed native qualification is claimed.

The first migration test run passed 11 and failed one because its fixture copied only JSON files
from historical qualification blueprints, omitting card.yaml. The corrected fixture copies all
actual blueprint files; it passed 12. The first combined historical run passed 24 and failed its
v1/v2-only physical epoch assertion. The corrected test accepts the exact v3 pair and checks the
literal anchor/provenance additions, preserving its historical preimage assertions. First logs
and formatting observations are retained under `_generated/source-checks`.

## Review and qualification boundary

Root approved this bounded historical-witness design before implementation and independently
reviews this source checkpoint. Native source arithmetic and all original 933 authority byte witnesses
and 66 expected-case obligations remain preserved; this is not a fresh 933-case execution claim.
After review/integration, fresh actual Python/Rust installed/public 66-case qualification and
changed-resource negatives must bind the new contract, packages and source. Current live-authoring
validation must pass independently, and changed-source reports require actual executions.
No availability status, registry, shared schema, role catalog, or unrelated dependency changes
are included. Root owns the separate R6 metadata/schema admission.

## Installed Python witness-alias follow-up

Root source review identified that development assembly refused a witness symlink while the
actual Python SDK resource reader allowed an alias to another same-hash file inside its bundle.
The follow-up uses only the hash-checked contract historical-schema reference to reject symlink
components for that single authority member. Other 932 readers retain their previous behavior.
A focused metadata-preaccess test first accepts the exact physical context, then replaces only
the witness with an internal alias of identical d419 bytes and requires profile_unavailable.
The prior anchor-only Python gate source is retained verbatim for historical compatibility tests.
No scientific payload/evaluator is invoked by this test.
