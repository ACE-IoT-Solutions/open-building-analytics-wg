.PHONY: lint test conformance conformance-profiles conformance-cw-primary conformance-utility-si conformance-terminal-setback conformance-full web wasm python rust sql cards axon cdl kb-roles

OBA_CDL_CLI ?= cdl
# Byte-pinned zone source/evidence is checked by custody validators, not reformatted.
RUFF_FROZEN = packages/python/src/open_building_analytics/zone_comfort/bundle
# The qualified SDK entry deliberately appends named exports after the base API.
RUFF_EXPORTS = --extend-per-file-ignores packages/python/src/open_building_analytics/__init__.py:E402
RUFF_EXPORT_FORMAT = packages/python/src/open_building_analytics/__init__.py
EVIDENCE = uv run python -m conformance.incremental
PROFILE_REPORTS := $(foreach profile,szvav oa1 chw1,$(foreach language,python rust,conformance/profile-results/$(profile)-$(language).json)) $(wildcard conformance/profile-results/cw3-python.json conformance/profile-results/cw3-rust.json conformance/profile-results/utility-si-sql.json conformance/profile-results/zone-comfort-python.json conformance/profile-results/terminal-setback-python.json)

lint:
	uv run python scripts/sync_rust_package.py --check
	uv run python -m scripts.rust_package.test_fixtures --check
	uv run ruff check --extend-exclude $(RUFF_FROZEN) $(RUFF_EXPORTS) packages/python packages/sql/harness packages/sql/tests packages/axon packages/cdl scripts conformance
	uv run ruff format --check --config 'format.exclude = ["$(RUFF_FROZEN)/**", "$(RUFF_EXPORT_FORMAT)"]' packages/python packages/sql/harness packages/sql/tests packages/axon packages/cdl scripts conformance
	uv run python scripts/check_types.py
	uv run python scripts/check_file_length.py
	uv run python scripts/check_links.py

python:
	uv run pytest packages/python/tests
	uv run python scripts/vectors/mutants.py

rust:
	cargo fmt --all -- --check
	cargo clippy --workspace --all-targets -- -D warnings
	cargo test --workspace

sql:
	uv run pytest packages/sql/tests packages/sql/openfdd_profile/tests
	$(EVIDENCE) --language sql --out conformance/results/sql-duckdb.json -- python packages/sql/harness/run.py --engine duckdb --rules '{rule}' --out '{out}'

cards:
	uv run python scripts/check_lbnl_illustration.py
	uv run python scripts/check_lbnl_observations.py
	uv run python scripts/check_lbnl_fpu.py
	uv run python scripts/validate_lessons.py
	uv run python scripts/validate_cards.py
	uv run python scripts/review_table.py --check --require-named-reviewer 'g36.mzvav.*'
	uv run python scripts/check_learning_tone.py --check
	uv run python scripts/glossary_data.py --check
	uv run python scripts/quiz_review.py --check
	uv run python scripts/validate_classifier_fixtures.py
	uv run python scripts/validate_roles.py
	$(MAKE) kb-roles
	uv run python scripts/check_sources.py
	uv run python scripts/build_rule_index.py --check
	uv run python scripts/check_lbnl_sources.py

kb-roles:
	uv run python -m scripts.validate_kb_roles --check
	uv run python -m scripts.audit_kb_roles --check

test:
	uv run python scripts/vectors/mutants.py
	uv run pytest
	$(MAKE) rust

axon:
	uv run python packages/axon/container/build.py --image-cache packages/axon/build/runtime/runtime-image.tar
	uv run python packages/axon/harness/generate_lib.py --check
	uv run python packages/axon/harness/build_lib.py
	uv run python packages/axon/harness/contracts.py
	uv run python packages/axon/harness/utilities.py
	uv run python packages/axon/harness/utility_contracts.py
	uv run python packages/axon/harness/guide_example.py
	uv run pytest packages/axon/tests
	$(EVIDENCE) --language axon --batch --artifact packages/axon/build/results.json --artifact packages/axon/build/generated/actual.json --out conformance/results/axon.json -- python -m packages.axon.runner --rules '{rule}' --out '{out}'
	uv run python packages/axon/tests/check_python_parity.py

cdl:
	cargo fmt --manifest-path packages/cdl/Cargo.toml -- --check
	cargo clippy --manifest-path packages/cdl/Cargo.toml --all-targets --locked -- -D warnings
	cargo test --manifest-path packages/cdl/Cargo.toml --locked
	uv run pytest packages/cdl/tests packages/cdl/generator/test_runner.py packages/cdl/modelica/
	uv run python -m packages.cdl.generator.export_defaults
	uv run python -m packages.cdl.modelica.export_profiles
	uv run python -m packages.cdl.replay_hand
	$(EVIDENCE) --language cdl --batch --artifact packages/cdl/build/canonical/bundle.json --artifact packages/cdl/build/canonical/results.json --artifact packages/cdl/build/canonical/graphs --out conformance/results/cdl.json -- python -m packages.cdl.generator.run --root . --artifacts packages/cdl/build/canonical conformance --rules '{rule}' --out '{out}'
	uv run python -m packages.cdl.generator.native_trace --native-root . --bundle packages/cdl/build/canonical/bundle.json --out packages/cdl/build/native-trace.json
	uv run python -m packages.cdl.generator.compare_trace packages/cdl/build/canonical/results.json packages/cdl/build/native-trace.json --bundle packages/cdl/build/canonical/bundle.json --out packages/cdl/build/native-parity.json
	uv run python packages/cdl/validate_graphs.py packages/cdl/build/canonical/graphs --cli "$(OBA_CDL_CLI)" --out packages/cdl/build/canonical/published-cli-validation.json
	uv run python packages/cdl/validate_graphs.py packages/cdl/rules --cli "$(OBA_CDL_CLI)" --out packages/cdl/build/default-cli-validation.json
	uv run python packages/cdl/validate_graphs.py packages/cdl/rules/handbuilt --cli "$(OBA_CDL_CLI)" --out packages/cdl/build/hand-cli-validation.json

conformance:
	$(EVIDENCE) --language python --out conformance/results/python.json -- python -m open_building_analytics.conformance --rules '{rule}' --out '{out}'
	uv run python scripts/check_sql_portability.py
	$(EVIDENCE) --language rust --out conformance/results/rust.json -- cargo run -p oba-cli -- conformance --rules '{rule}' --out '{out}'
	$(MAKE) conformance-profiles
	uv run python conformance/build_matrix.py --profile-reports $(PROFILE_REPORTS)

# Deliberate full replay; ordinary builds reuse matching evidence.
conformance-full:
	OBA_CONFORMANCE_FORCE=1 $(MAKE) conformance

conformance-profiles:
	$(EVIDENCE) --language python --profile oba-unitary-szvav-json-v1 --out conformance/profile-results/szvav-python.json -- python -m open_building_analytics.conformance --profile oba-unitary-szvav-json-v1 --out '{out}'
	$(EVIDENCE) --language rust --profile oba-unitary-szvav-json-v1 --out conformance/profile-results/szvav-rust.json -- cargo run -p oba-cli -- profile-conformance --profile oba-unitary-szvav-json-v1 --out '{out}'
	$(EVIDENCE) --language python --profile openfdd-minimum-oa-postgres-16b34032-v1 --out conformance/profile-results/oa1-python.json -- python -m open_building_analytics.conformance --profile openfdd-minimum-oa-postgres-16b34032-v1 --out '{out}'
	$(EVIDENCE) --language rust --profile openfdd-minimum-oa-postgres-16b34032-v1 --out conformance/profile-results/oa1-rust.json -- cargo run -p oba-cli -- profile-conformance --profile openfdd-minimum-oa-postgres-16b34032-v1 --out '{out}'
	$(EVIDENCE) --language python --profile openfdd-chw-low-dt-postgres-16b34032-v1 --out conformance/profile-results/chw1-python.json -- python -m open_building_analytics.conformance --profile openfdd-chw-low-dt-postgres-16b34032-v1 --out '{out}'
	$(EVIDENCE) --language rust --profile openfdd-chw-low-dt-postgres-16b34032-v1 --out conformance/profile-results/chw1-rust.json -- cargo run -p oba-cli -- profile-conformance --profile openfdd-chw-low-dt-postgres-16b34032-v1 --out '{out}'

	uv run python scripts/cw_primary/profile_availability.py --run

conformance-cw-primary:
	$(EVIDENCE) --language python --profile openfdd-condenser-water-pandas-16b34032-v1 --out conformance/profile-results/cw3-python.json -- python -m open_building_analytics.conformance --profile openfdd-condenser-water-pandas-16b34032-v1 --out '{out}'
	$(EVIDENCE) --language rust --profile openfdd-condenser-water-pandas-16b34032-v1 --out conformance/profile-results/cw3-rust.json -- cargo run -p oba-cli -- profile-conformance --profile openfdd-condenser-water-pandas-16b34032-v1 --out '{out}'

# Use an installed SDK artifact and an explicitly owned PostgreSQL17.12 server.
# RAW_OUT must be fresh: the runner refuses to overwrite an existing campaign.
conformance-utility-si:
	@test -x "$(OBA_UTILITY_PYTHON)" -a -n "$(OBA_UTILITY_SQL_SOCKET)" -a -n "$(OBA_UTILITY_SQL_USER)" -a -n "$(OBA_UTILITY_RAW_OUT)" || (echo 'Set OBA_UTILITY_PYTHON to the installed SDK interpreter; set OBA_UTILITY_SQL_SOCKET, OBA_UTILITY_SQL_USER and fresh OBA_UTILITY_RAW_OUT'; exit 1)
	"$(OBA_UTILITY_PYTHON)" -B -m conformance.profile_runner --profile oba-utility-si-pg17.12-v1 --language sql --sql-socket "$(OBA_UTILITY_SQL_SOCKET)" --sql-port "$(or $(OBA_UTILITY_SQL_PORT),5432)" --sql-user "$(OBA_UTILITY_SQL_USER)" --raw-out "$(OBA_UTILITY_RAW_OUT)" --out conformance/profile-results/utility-si-sql.json

# Run the named candidate through a genuine installed Python artifact.
conformance-terminal-setback:
	@test -x "$(OBA_TERMINAL_PYTHON)" -a -n "$(OBA_TERMINAL_RAW_OUT)" || (echo 'Set OBA_TERMINAL_PYTHON to the installed SDK interpreter and OBA_TERMINAL_RAW_OUT to a fresh output directory'; exit 1)
	"$(OBA_TERMINAL_PYTHON)" -B -m conformance.profile_runner --profile openfdd-vav2-pandas-16b34032-v1 --language python --raw-out "$(OBA_TERMINAL_RAW_OUT)" --out conformance/profile-results/terminal-setback-python.json

wasm:
	bash scripts/build-wasm.sh

web:
	cd web && npm ci
	uv run python scripts/check_rust_types.py --check
	$(MAKE) wasm
	cd web && npm run content && npm run typecheck && npm test && npm run lint && npm run format:check && npm run build
	cd web && node tests/source-screening-unavailable-proof.mjs pkg
	cargo build -p oba-cli --locked
	cd web && OBA_PLAYWRIGHT_USE_DIST=1 uv run python ../scripts/szvav_package/browser_inputs.py --rust-cli ../target/debug/oba-cli --playwright
	cd web && npx playwright test --config playwright.library.config.ts --project base-path --output=test-results/mounted --workers=1
