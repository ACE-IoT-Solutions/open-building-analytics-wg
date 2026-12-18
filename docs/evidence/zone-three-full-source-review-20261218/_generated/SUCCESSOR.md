# Source-only successor proposal2

Freeze1, all five qualified raw modules, WHOLE-HAND8 and additive WHOLE-HAND17
remain unchanged. This successor changes exactly four runtime source members:

* `zone_shared/text.py` calls ordinary Python str/repr, preserving the Source's
  natural conversion errors, integer digit limit and recursive-container behavior.
  It does not use the primary profile's broader owned-integer formatting policy.
* `zone_shared/duration.py` calls the exact pandas `values.dt.total_seconds()`
  intrinsic used by16b base32–87. It does not adopt the primary UNLINKED numeric
  replica or its private exact-type/unit guards. No process-global setting changes.
* `quality.py` returns normalized Series mapping without assigning a frame.
  Its informational role_units.get(role) evaluation is retained in the same
  order, including natural errors, although the returned unit is unused.
* `engine.py` assigns only on apply_quality=True after required-quality skips,
  outside the original catch. Type normalization converts once as original
  site_model170–183, rather than the primary helper's repeated conversion.
  The original three _ctx_from_df string conversions always occur before caller
  site/building overrides, including the unused equipment_type conversion.

These changes restore Source operations and observable error/assignment order;
no predicate, threshold, parameter, arithmetic ordering, hand expectation,
original input/result authority, status policy or capability is changed.

All other prior runtime members retain exact bytes.25 shared leaf/data members
remain byte-exact copies; text/duration are explicitly private Source adapters.
REUSE-SOURCE-before.json and PREVIOUS-MANIFEST.json retain the original lineage;
REUSE-SOURCE.json records current adapter hashes alongside their original hashes.
Inherited STATUS/PHASE-MAP documents describe the earlier source-authoring
checkpoint; this note is the current successor correction.

Exact four-file diff, before/after hashes and pinned Source excerpts are in the
external sibling successor2-review directory. Static AST/Ruff checks only;
no import, constructor, runtime, materializer, native, Source or public call has
occurred. This is a proposal for parent review, not an execution authorization.
