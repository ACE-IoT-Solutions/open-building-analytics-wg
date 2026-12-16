"""Exact metadata scope of the unavailable OA-1 aggregate profile."""

PROFILE = "openfdd-minimum-oa-postgres-16b34032-v1"
RULE = "openfdd.oa-1"
AUTHORITY = "oba-openfdd-oa1-hand-source-20261216-v1"
OUTPUT = "oba-openfdd-minimum-oa-aggregate-v1"
TRANSPORT = "oba-openfdd-minimum-oa-json-v1"
MANIFEST = "spec/evaluation-profiles/_generated/oa1-aggregate-v1.json"
SOURCE_ERROR = "Source float8 arithmetic is not representable."
LANGUAGES = ("python", "rust", "sql", "r", "axon", "cdl")
KINDS = {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"}
PYTHON_API = "open_building_analytics.minimum_oa.evaluate_exact"
RUST_API = "oba_rules::minimum_oa::evaluate_raw"
PRESERVATION_SHA = "5f7d6c972937409ab3ba53b562e1855226e4dd3be4500f04a21f314d27f95948"
