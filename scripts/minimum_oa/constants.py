"""Exact metadata scope of the independently qualified OA-1 aggregate profile."""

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

METADATA_SHA = "b315d126663103ed96810bf5affa8a2eb887daf54131ac51e64bee826efda6f9"
QUALIFIED_SHA = "8aec5a684cdcf06924db26b3f03e93bf6555885419988e09932cd678e4533186"
PROFILE_PATHS = {
    "python": "packages/python/src/open_building_analytics/minimum_oa/public.py",
    "rust": "packages/rust/crates/oba-rules/src/minimum_oa/mod.rs",
}
