# Proposed physical R APAR admission fixture

This is a source-only plan, not execution authorization. Candidate runtime is `6d0f9887`; later evidence commits do not alter package source. Public production cards and all 1,347 original authorities remain untouched. Root reviews the exact overlay and commands before any positive numerical invocation.

Create `/work/positive-fixture` inside the existing protected container using fresh copies of only AGENTS.md, packages/r, rules, classifiers, spec and the existing small docs context. Do not copy private libraries, build products or proof directories. Verify every copied source/card/helper byte against the current context manifest first. The original source tree and installed NIM libraries stay intact. New build/library/proof directories must be absent and are created exclusively.

The only overlay is the R implementation object's two fields in each of `rules/apar/r01/card.yaml` through `r28/card.yaml`:

```diff
     "r": {
-      "path": null,
-      "status": "not_implemented",
+      "path": "packages/r/R/apar-api.R",
+      "status": "implemented",
```

Apply exactly one byte-pattern substitution per card, then parse both versions and assert that reversing those two fields makes each object equal to its original. Pin both full original and fixture card bytes. All notes, other implementations, parameters, expressions, inputs and expected values must match exactly. The pre-native notes remain historical in this isolated physical test fixture; this is not production metadata admission. Verify all 1,347 original pins on the untouched original context before and after. On the fixture, verify every original pin except exactly those 28 cards, whose complete two-field deltas must match the reviewed overlay.

Commands proposed, each with unique command/log/output and nonzero failure propagation:

```sh
Rscript --vanilla /work/positive-fixture/packages/r/tools/sync-cards.R /work/positive-fixture
# cwd /work/positive-build; R_LIBS_USER=/work/library-positive
R CMD build --no-build-vignettes --no-manual /work/positive-fixture/packages/r
R CMD INSTALL --library=/work/library-positive /work/positive-build/openbuildinganalytics_0.1.0.tar.gz
# Same library; no user/site startup code except the frozen error-frame handler.
Rscript --no-environ --no-site-file --no-save --no-restore /work/positive-fixture/packages/r/tools/check-apar-priority.R --root /work/positive-fixture --phase admitted --out /work/proof/positive-priority/receipt.json
Rscript --no-environ --no-site-file --no-save --no-restore /work/positive-fixture/packages/r/tools/capture-apar.R --root /work/positive-fixture --out /work/proof/positive-capture/actual351.json
```

Before admitted priority or capture, explicitly verify actual installed package source/card/helper custody, the package archive hash, all 28 installed APAR IDs/policy/rule numbers/status/path, and exactly 59 native IDs (31 existing plus 28 APAR). The negative fixture priority cases verify availability no longer hides malformed params/unsupported streaming/output preservation; no mocked availability or namespace replacement is used. Give each command its own frozen error-frame dump path. Stop at the first genuine mismatch and preserve partial JSONL, reservation, actual bodies and dump. No existing output is deleted or replaced.

The capture uses the actual exported installed `oba_run_apar` for every frozen case. It writes each full five-field actual record to an exclusive adjacent JSONL sidecar before proceeding; only all 351 identities publish the completed array. Existing raw CSV and explicit UTC transport remain unchanged. No expected value comes from the candidate.

An independent saved-output verifier will require exact identities and five fields; recursively compare keys, JSON logical/numeric/null kinds, array order and binary64 bits including negative zero. Compare raw/confirmed/summary to each original literal golden as independent coverage. Separately compare all five fields to both byte-pinned preexisting Python and Rust 351 captures as regression evidence, without calling either implementation. Keep these claims separate from the already passed independent hand-control banks/context/arithmetic/clock authorities. Full five-field parity must not be inferred from summary matches.

After first output comparison, verify fixture/source/authority/package custody again and preserve the actual installed library plus source package and every partial or completed response. No production card edit, public conformance declaration, integration, push, performance test or timing claim is authorized by this plan. Full R package quality checks remain a separate required step.
