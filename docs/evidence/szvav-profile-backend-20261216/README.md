# Isolated profile backend review patch

Implementation commit `fa06e75e`, based on `ec6ffb5d`, is isolated from the SDK
production worktree. The Root-reviewed design is
`docs/plans/szvav-additive-admission-protocol-20261216.md`. Exact profile/transport ID:
`oba-unitary-szvav-json-v1`; CURRENT authority:
`oba-szvav-native-hand-20261216-v2`.

The patch adds optional profile capability schemas, separate profile report schemas
and membership registry, explicit runner dispatch, domain-separated provenance and
independent per-card profile matrix cells. It validates the original 363 condition
and 155 shared operational identity/hash inventory. Family totals are never copied
into individual card denominators. The shared 155 appear once at policy scope.

Global and profile report loaders reject the other namespace. Profile-only evidence
cannot verify globals; missing/unavailable capability stays not implemented, while
an available declared profile with missing/stale/failed/Level-1 evidence is failing.
No actual card declarations, global statuses, native public gates, UI behavior or FCU
coverage/implementation changed. Generated card types are the required schema output.
Independent review is still required before profile/gate admission. Rules remain
educational reference screening logic, not commissioned controls.

The focused run passed 341 tests: new membership/namespace/source-drift/strict-number
and declared-profile failure tests, plus existing schema, schedule matrix and verified
card regressions. The runner fixture exercises 253 literal requests (226 distinct raw
request/rule pairs) and exact full-response mismatch detection; it does not claim new
native mathematical conformance. Previously committed production package evidence
remains separately scoped. No SDK recut or new Rust1.85 extracted campaign ran here.

Commands (workspace `/tmp/oba-szvav-profile-backend-20261216`):

```sh
UV_PROJECT_ENVIRONMENT=/tmp/oba-szvav-profile-schema-venv uv run pytest conformance/tests/test_evaluation_profiles.py conformance/tests/test_schedule_matrix.py conformance/tests/test_logic_schema_factoring.py conformance/tests/test_schemas.py packages/python/tests/tooling/test_verified_card_guard.py -q
UV_PROJECT_ENVIRONMENT=/tmp/oba-szvav-profile-schema-venv uv run ruff check conformance/profiles.py conformance/profile_matrix.py conformance/profile_runner.py conformance/tests/test_evaluation_profiles.py conformance/build_matrix.py packages/python/src/open_building_analytics/conformance.py
UV_PROJECT_ENVIRONMENT=/tmp/oba-szvav-profile-schema-venv uv run pyrefly check conformance/profiles.py conformance/profile_matrix.py conformance/profile_runner.py packages/python/src/open_building_analytics/conformance.py
cargo fmt --all
CARGO_HOME=/tmp/oba-fc06-cargo-cache CARGO_TARGET_DIR=/tmp/oba-szvav-profile-cargo-target CARGO_INCREMENTAL=0 cargo check -p oba-cli --offline
CARGO_HOME=/tmp/oba-fc06-cargo-cache CARGO_TARGET_DIR=/tmp/oba-szvav-profile-cargo-target CARGO_INCREMENTAL=0 cargo clippy -p oba-cli --offline -- -D warnings
npm --prefix web ci --ignore-scripts --no-audit --no-fund
npm --prefix web run types:generate
npm --prefix web run types:check
python scripts/check_file_length.py
```

All final listed checks passed. The preserved initial types log records two inferred
return-type failures; an explicit typed runner result fixed both, and the final explicit
pyrefly command reported zero errors. No persistent validation cache was introduced.

Independent review found noncanonical condition aliases could reach a verified0/0
cell. The corrective patch uses an exact14-ID/type table without integer parsing
and requires a nonempty own manifest subset. Fourteen aliases/malformed IDs, the
explicit empty-subset defense and existing valid subset/global separation checks
pass (17 tests). Ruff and explicit module pyrefly pass. Historical fa06/8bf receipt
bytes remain preserved; this correction requires peer re-review before admission.
