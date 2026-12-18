# Exact twelve-rule SQL metadata custody helpers

The [card helper](../../../scripts/source_sql_custody.py) authenticates the committed
twelve-card proposal index, complete before/post witnesses and lexical SQL-only
spans. It accepts only either exact reviewed card image and restores only its exact
beforeimage. Foreign capability edits, other target mutations, wrong original
hashes and missing, changed or aliased witnesses receive no preservation exception.

The [schema helper](../../../scripts/source_sql_schema.py) authenticates compressed
whole-document witnesses and their semantic hashes. Forward application requires
the exact pre-schema; inverse custody peels only the exact complete proposed schema.
Unknown schema mutations remain visible to existing validators. No schema/card
application or historical-chain integration occurs merely by importing these helpers.

All 31 focused metadata controls pass. They cover every complete card pair, foreign
capability mutations on all twelve IDs, wrong original SHA, current byte mutation,
missing/changed/aliased witnesses and exact/unknown whole-schema behavior. Ruff,
formatting and explicit Python 3.13 type checks pass. The independent source review
and receipt are retained alongside this document; no evaluator or database was run.

Batch admission, semantic validator alternatives, historical inverse composition,
isolated fixture closure, the shared CW authority recut and actual production
artifacts remain prerequisites. These per-card/schema helpers do not establish
those broader gates or current conformance reports.
