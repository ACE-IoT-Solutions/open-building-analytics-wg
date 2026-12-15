# Preserved first failures and corrections

- Initial Ruff check found an unused datetime.timezone import in the new pureclock
  metadata helper. It was removed; final Ruff check/format passed.
- Fresh-worktree web typecheck lacked ignored WASM declarations:
  `_generated/web-types-first.log.gz`. Reusing main's ignored package then revealed
  that package was stale and lacked existing Source/APAR/AIRCx exports:
  `_generated/web-types.log.gz`. Root supplied the exact current-baseline C6 generated
  package at `/tmp/oba-aircx-native-current-admission-20261215/web/pkg`; final web
  typecheck passed with it. No fake declarations or native rebuild was used.
- The new native-schema separation test found unresolved relative references to
  vpacc-vector-expected.schema.json: `_generated/pytest-native-schema-first.log.gz`.
  Registering that schema first exposed its intentionally absent $id:
  `_generated/pytest-registry-first.log.gz`. The shared validator now registers an
  explicit filename fallback while preserving every existing identified resource.
  Final focused run:260passed. Original expected files were never rewritten.
- Full content generation exposed broad catalog provenance/capability churn from
  the changed corpus digest. This was not a scientific evaluation failure. Those
  unrelated snapshots were restored; only the VPACC count/links/schema/download
  assets and their actual inventory hashes remain changed. Final global
  corpus-bound publication regeneration is explicitly deferred to integration.

Scientific first findings remain in first-discrepancy.json and the unchanged
independent-source-review.original.md. This overlay resolves the typed-input issue,
retains the fractional-origin witness, and adds the discriminating hand case.
Fresh independent review remains pending; no native candidate or rich golden
corpus has been authored in this phase.

The final whitespace check flagged trailing spaces inside the preserved raw pytest
tracebacks. All raw logs are compressed losslessly with deterministic gzip
headers, preserving exact first-failure bytes while keeping source diff checks clean.
