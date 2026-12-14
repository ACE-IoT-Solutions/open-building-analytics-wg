# Python

Python package and preserved legacy API (PY / F).

## Catalog and batch profiles

Schema 0.3 catalogs expose 31 definitions: 16 canonical rules and 15 rules in the
separate pinned `openfdd-postgres-16b34032-v1` source profile. Both sets execute
through `open_building_analytics.run`; source dispatch precedes canonical
preprocessing. This is a native Python implementation of the pinned source
semantics, not a PostgreSQL subprocess or an assertion of canonical equivalence.

Source results add `profileId`, exact nullable decimal `sourceSummary` strings,
and captured `sourceExecution` evidence. Numeric diagnostics remain numeric
series; literal types, override keysets, exact microsecond clocks, operand
provenance and suppression counters are separate typed evidence. Existing
canonical result JSON is unchanged. Source semantics are retrospective and
batch-only; they must not be interpreted as canonical streaming alarms.

Use `source_profile.read_source_csv(path)` for Source CSV transport; it retains
UTC text and reserved equipment_id labels before numeric role parsing. Distinct
labels, including `01` versus `1`, are refused by the native one-equipment guard.
The canonical numeric CSV loader retains its previous behavior.

Source input may retain UTC text or exact microsecond coordinates. Original-row
plotting coordinates are included only when a unique binary64 second coordinate
round-trips to the exact clock. The native source API supports a broader clock
domain than browser typed arrays. Unrepresentable arithmetic or unsupported
input/profile shapes produce typed errors, not fabricated unknown assessments.

Declared unavailable targets stay excluded from their conformance selector;
a claimed capability without a kernel must fail. A definition or native
implementation status does not by itself establish fresh conformance evidence.
