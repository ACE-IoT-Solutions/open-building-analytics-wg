# Six-rule native SQL metadata admission

This batch adds PostgreSQL availability for AHU-DUCTHI, AHU-SATDEV, AHU-SIMUL, CMD-1, DMP-1 and VLV-1. Each card moves revision2→3 and changes only its SQL implementation record to `implemented`, its exact per-rule pinned SQL template path, and scoped educational notes. Card reviewstate staysdraft. Native Python/Rust and all other fields remain unchanged. Matrix verification comes from actual PostgreSQL evidence, not the declaration. No whole-rule/source/legal verification is asserted.

Baseline-only historical/profile fixture corrections are separate commits addfa2a4, db5776e2,58152649 and92f3d857, with no SQL dependencies. Source-only implementation1fabc123 is merged on Root base0381e98a (merge19a5b566). All69 runtime Python/SQL/JSON members excluding catalog copies remain byte-identical to that source merge; all64 resource-manifest members verify. Only six package catalog metadata copies change to match their real cards. The original SQL performs every scientific predicate, hold, confirmation, counter, status and source summary; transport/renderer science is unchanged. Source15 registry, original SQL/codec assets,159 public/183 private cases,117 control facts and expected bytes remain intact. No SDK rebuild is claimed or needed for unchanged scientific source; prior physical source/SDK custody and independent runtime review remain separate, pinned evidence.

`preimage-inventory.json` and `_generated/preimages` preserve the exact six original cards and schema. The separate fixed6 metadata guard admits only those SQL records and revision increments. It does not widen `unitary_profile_custody` or its exact14 card namespace. The schema changes only the existing sourceScreening SQL node and adds implemented-only exact cardID/sourceRuleId/template pairings. Its canonical96f4220d… postimage projects exactly to original13611945… before the existing profile and historical guards. Unknown schema mutations remain unprojected and fail older proofs. The old110-card aggregate digest remains37b290bd…: callers use strict reviewed SQL6 and existing SZVAV14 preimages instead of replacing the digest. Other110 cards retain identical pre/post schema validation outcomes.

Actual PostgreSQL17.12 execution produces159 unique Level2 passing public cases, retaining each of six original per-rule reports and logs. The combined `_generated/reports/sql-postgres-six.json` has a freshly computed, unchanged-through-run corpus digest and actual runtime metadata. It is a scoped report; canonical reports and Root's matrix are untouched. `_generated/six-sql-cells.json` verifies only these six SQL cells, explicitly PostgreSQL-only. DuckDB receives zero passing credit; six live positive-availability refusals return unsupported_engine before request-file, payload or DSN access. Physical originalNIM and bad-card roots retain six API/CLI guards each, for18 API and18 CLI controls total.

Validation:570 corpus/control/guard/schema tests pass. An additional schema-family run passed249 checks and exposed one historical catalog proof that had not projected earlier14-profile additions; its corrected19-test catalog suite passes, retaining the original aggregate digest. The new matrix negatives reject DuckDB-only and missing-case evidence. Candidate schema tests reject30 cross-card paths,30 cross-source IDs and24 aliases/status substitutions. Final Ruff, pyrefly0 errors,500-line check, generated-types check and standalone strict TypeScript compilation pass. The first full conformance run passed1234 with1skip and10 failures; strict historical projections, complete CLI fixture authority context and seven metadata bundle mirrors resolve those failures in focused reruns. The final full conformance rerun passes1244 with1skip and0failures. No skipped check is counted as conformance evidence.

The required `npm --prefix web run types:generate` ran and committed its generated hash. Optional full Vue typechecking is blocked in this isolated checkout by missing current combined WASM declarations. Two real older artifact declarations were tried, their missing-export failures retained, and their temporary copies removed; no stubs, WASM builds or SDK recuts were made. This is not a SQL/generated-type failure or a frontend validation claim.

First failures are retained:97pass/6 original-schema rejections; an interim whitespace-only canonical-schema test assumption; the historical110-card proof; initial missing local Node dependencies; and an external guard-script import setup error. No expected values or scientific outputs were adjusted to resolve them.

Source admission checkpoint:17675ab2. The final evidence-only receipt adds the completed full conformance result.

Commands, from the isolated worktree:

```sh
UV_PROJECT_ENVIRONMENT=/tmp/oba-firstsix-sql-admission-env-20261216 OBA_POSTGRES_DSN=postgres://acedrew@127.0.0.1:55432/postgres uv run pytest -q packages/sql/tests/source_screening conformance/tests/test_source_screening_metadata.py conformance/tests/test_firstsix_sql_custody.py conformance/tests/test_profile_custody.py
UV_PROJECT_ENVIRONMENT=/tmp/oba-firstsix-sql-admission-env-20261216 uv run python scripts/firstsix_sql/admission.py --out /tmp/oba-firstsix-sql-admission-reports-20261216 --dsn postgres://acedrew@127.0.0.1:55432/postgres
UV_PROJECT_ENVIRONMENT=/tmp/oba-firstsix-sql-admission-env-20261216 uv run pytest -q conformance/tests/test_source_catalog_admission.py
UV_PROJECT_ENVIRONMENT=/tmp/oba-firstsix-sql-admission-env-20261216 CARGO_HOME=/tmp/oba-fc06-cargo-cache CARGO_TARGET_DIR=/tmp/oba-firstsix-sql-admission-conformance-cargo-20261216 CARGO_INCREMENTAL=0 uv run pytest -q conformance/tests
npm --prefix web run types:generate
npm --prefix web run types:check
web/node_modules/.bin/tsc --noEmit --skipLibCheck --strict --target ES2022 --module ESNext --moduleResolution bundler web/src/lib/generated/cards.ts
python3 scripts/check_file_length.py
```

`receipt.json`, source inventory, exact checks/logs and the unchanged independent runtime review are retained alongside this document. Report provenance must be computed again if Root integration changes any hashed input. There are no timings, expected writers, canonical report replacements, publication or outreach in this batch.
