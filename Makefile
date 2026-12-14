.PHONY: lint test conformance web wasm python rust sql cards axon

lint:
	uv run ruff check packages/python packages/sql/harness packages/sql/tests packages/axon scripts conformance
	uv run ruff format --check packages/python packages/sql/harness packages/sql/tests packages/axon scripts conformance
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
	uv run pytest packages/sql/tests
	uv run python packages/sql/harness/run.py --out conformance/results/sql-duckdb.json

cards:
	uv run python scripts/check_lbnl_illustration.py
	uv run python scripts/check_lbnl_observations.py
	uv run python scripts/validate_lessons.py
	uv run python scripts/validate_cards.py
	uv run python scripts/validate_classifier_fixtures.py
	uv run python scripts/validate_roles.py
	uv run python scripts/check_sources.py
	uv run python scripts/build_rule_index.py --check
	uv run python scripts/check_lbnl_sources.py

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
	uv run python -m packages.axon.runner --rules '*' --out conformance/results/axon.json
	uv run python packages/axon/tests/check_python_parity.py

conformance:
	uv run python -m open_building_analytics.conformance --rules '*' --out conformance/results/python.json
	uv run python packages/sql/harness/run.py --out conformance/results/sql-duckdb.json
	uv run python scripts/check_sql_portability.py
	cargo run -p oba-cli -- conformance --out conformance/results/rust.json
	uv run python conformance/build_matrix.py

wasm:
	bash scripts/build-wasm.sh

web:
	cd web && npm ci
	uv run python scripts/check_rust_types.py --check
	$(MAKE) wasm
	cd web && npm run content && npm run typecheck && npm test && npm run lint && npm run format:check && npm run build
	cd web && npx playwright test --workers=1
	cd web && npx playwright test --config playwright.library.config.ts --project base-path --output=test-results/mounted --workers=1
