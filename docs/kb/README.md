# Rule knowledge graph: implementation status

The knowledge graph will connect equipment, point requirements, rules, fault concepts and
sources, so a user can select and compare checks for their actual equipment. The first
delivery establishes KG0 and the start of KG1. Equipment discovery now uses the
canonical vocabulary in the portal; point-based applicability and the graph explorer remain future work.

## Available now

- [Equipment discovery](equipment-discovery.md): canonical aliases and narrower
  equipment scopes drive the library filter and search, with JSON/RDF exports.
  Source card labels remain intact and no site eligibility is inferred.
- [Equipment application profiles and point requirements](equipment-profiles.md):
  S223/Brick class identities, executable SHACL constraints and Brick member classes
  for all 17 AIRCx point cohorts; the shared point-class filter spans source families.
- [Prior-art review](prior-art.md) and [scope](scope.md), with
  [owner decisions](../plans/README.md#knowledge-graph-decisions).
- Complete unchanged, hash-pinned Brick 1.5.0 and its BSD license.
- [Inventory of all 169 current roles](role-inventory.md), identifying 146 used by 127 cards.
- [Explicit Brick deprecations](brick-deprecations.md), distinguished from aliases.
- [Pilot mapping review](role-map-review.md), [APAR/VPACC review](domain-map-review.md),
  [source-specific review](source-map-review.md) and [generated coverage](mapping-coverage.md):
  all 169 inputs represented; 53 class proposals, 71 source-defined signals and 45 other inputs.
  The extension contains 14 point classes, two equipment classes and five numeric properties.
- [Typed authoring conventions and commands](../../spec/ontology/README.md), JSON Schema
  validation, deterministic extension generation and a blocking migration-readiness check.

The source registry still has nine Brick mappings and 160 null mappings. The separate draft
map represents all 169 inputs; 71 source-defined signals still need reviewed matching strategies.
These are different counts: proposed bindings have not replaced current bindings.

## Verification

```sh
make kb-roles
uv run pytest conformance/tests/test_kb_role_audit.py conformance/tests/test_kb_role_map.py conformance/tests/test_kb_mapping_domains.py
uv run pytest conformance/tests/test_kb_signal_representation.py conformance/tests/test_kb_notice_custody.py conformance/tests/test_kb_source_bindings.py
uv run python scripts/validate_roles.py
```

The KG tests cover source pins, class hierarchy, alias/deprecation distinctions, missing
and invalid mappings, input kinds, equipment constraints, extension generation/round-trip,
source representation preservation, and the incomplete/unreviewed migration gate. The focused
KG suite passes all 81 tests. The 26 related package/catalog regression tests also pass.
These establish tooling behavior, not scientific
conformance or domain approval. Existing cards, vectors and numerical implementations are unchanged.

The existing catalog-publication suite also passes (10 tests), as do `make cards`, focused
Ruff/format/type checks, frontend schema type generation/check and relative-link validation.
The subsequent Pages repair fixed the repository-wide type errors and passed lint, cards,
10,512 Python tests (1,461 local skips), and Rust formatting, Clippy and workspace tests in
an isolated source checkout. In the primary checkout, the file-length check still flags
the preexisting 1,211-line cleanup inventory at
`docs/reports/worktree-triage-20261219/worktrees.json`. New authored files remain under 500 lines.
Full native numerical suites were not replayed for this authoring/tooling change.
The existing report loader checked all seven global reports against current scoped inputs:
zero stale rules in Python, Rust, R, Axon, CDL, DuckDB or PostgreSQL. No scientific report
was rewritten or restamped by this check.

To demonstrate the gate, run:

```sh
uv run python -m scripts.validate_kb_roles --check --require-reviewed
```

It exits nonzero because three flow binding alternatives remain unmodeled and no domain
sign-off is recorded. Full draft-row coverage is separate from point-class coverage.

## Next acceptance criteria

Resolve the source-defined signals' matching strategies, preserve each input's meaning
independently of its carrier, model the flow alternatives, and review the complete map
with the owner.
Select point classes from source meaning and context; numeric or opaque encoding alone
does not require Boolean conversion, a physical sensor, or a non-point classification.
Only then start the behavior-preserving G36 rename pilot and re-establish its six-language
conformance. The mixing/economizer selector remains the K1 delivery target. Catalog expansion,
public ontology publication and external outreach follow later gates in the workplan.
