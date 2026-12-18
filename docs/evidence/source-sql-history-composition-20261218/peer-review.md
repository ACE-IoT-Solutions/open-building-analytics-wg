# SQL12 / R12 metadata composition — SOURCE CLEAR

Read-only source review of the current five helper changes and new
`test_source_sql_history.py`; no project helper was imported/called, no tests,
builds, scientific inputs or Root writes occurred. Independent standard-library
byte/JSON checks are retained in `check_data.py` and `data-receipt.json`.

All12 exact SQL preimages equal the corresponding R12 proposed card bytes.
All22 R12 before/proposed witness pairs and both complete SQL schema images match
their original pins. The SQL proposal index remains a4cc835c…, R12 index
bf4caa81…. Every SQL pair changes only its owned SQL capability block, with exact
raw bytes outside the declared span and all non-SQL parsed fields unchanged.
The actual Root snapshot remains a coherent before phase; no admission is inferred.

`r12_card_custody.preserves_metadata` retains the original SHA requirement and
original proposed-card hash. It peels SQL only when current bytes are not already
the exact R12 afterimage. The SQL inverse requires the complete pinned12-member
inventory/pairs and accepts only exact pre/post bytes; foreign/scientific/lexical
card edits therefore cannot become the R12 postimage. Non-SQL members return
untouched and still face the old exact R12 comparison. Original R12 historical
bytes remain unchanged. Missing/aliased current or witness paths are rejected by
the existing component-by-component safe-file readers; there is no ancestor or
missing-file fallback.

The schema inverse order is correct: SourceSQL25ca4817→2fb1e382, AIRCxSQL→aa966d1f,
CW symbol isolation→b8837b7c, VPACC SQL→dd413d1c, APAR SQL→034a650e, then existing
R12/CW/R-screening/joint inverses. The new inverse recognizes only a known whole
canonical document, not field-pattern peeling. Unknown schema mutations retain
their identity and fail older guards. Schema custody is intentionally canonical
JSON identity; card custody remains exact raw bytes.

`custody_paths` authenticates all12 card pairs/index and both compressed+canonical
schema witnesses before enumeration. The fixture closure is27 authority files
plus the two current helper-source paths; `r12_paths` carries those alongside
the existing R12 authority. `card_phase` requires one common exact phase for all12
current cards, and `metadata_phase` additionally requires the matching whole
schema. Partial/foreign/aliased states do not receive an exception.

The new tests cover complete before/after states, partial batches/schema mismatch,
all12 composed inverses, wrong original SHA, foreign/science/whitespace/index/live
alias mutations and whole-schema unknown changes. Existing tests separately cover
missing/aliased witnesses. This is source/data review, not an independent execution
claim for the parent-reported125 passing tests. A production-hook/canonical
admission is deliberately absent at this checkpoint.

The separately authored OCL custody addition is excluded from this verdict.
The parent-reported full-card gate's preexisting OCL3-member failures are not
closed by this SQL review; their helper/witness proposal requires separate review.
