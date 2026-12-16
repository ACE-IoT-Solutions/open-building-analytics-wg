# Shallow-checkout custody correction

The first hosted Python job for PR 50 failed one metadata custody assertion
because `git show 65e3d8c5:...` requires a historical object absent from the default
shallow Actions checkout. Its original outcome was 5,932 passed, one failed and
five skipped. This correction removes the test's repository-history dependency.

The exact original `input.csv` and `expected.json` for
`rules/vpacc/reheat-differential/vectors/invalid-command-0` were copied from full
commit `65e3d8c5e6def3cd20af3f0bc415d891ec4498a5` using their Git blob objects.
The files now reside in `_generated/shallow-checkout-preimages`. The adjacent
`preimage-custody.json` records full source commit, original path, Git blob ID,
SHA256, byte length and checked-in preimage location. This is a byte copy;
no expected value was regenerated and the current vector files are unchanged.

The custody test checks each preserved preimage against a literal SHA256, then
compares the current vector file byte for byte with that preimage. Its existing
schema, typed string `"0"`, companion numeric zero and fixture-admission assertions
are retained. It no longer calls Git. It has no history-fetch fallback or skip.

The complete first hosted job log is retained as deterministic gzip at
`_generated/shallow-checkout-preimages/hosted-python-first-job.log.gz`.
`hosted-python-first-job.json` records the connector's complete decoded log's raw
UTF-8 SHA256, archive SHA256, byte length, leading-BOM preservation, run/job IDs
and original job metadata. This receipt is lossless and is not a rerun.
The job is Python `152823501625`, run `49623059035`, in
`ACE-IoT-Solutions/open-building-analytics-wg`.

The 21 tests in `test_vpacc_contract_corrections.py` pass. The corresponding raw
log is preserved as `owned-21-tests.log.gz` beside the preimages. Build logs and
`package-payload-proof.json` show that the fixed wheel rebuilt from its source
distribution is byte-identical to the base wheel, including all 263 members.
The wheel excludes this repository custody test and its evidence preimages.
The wheel SHA256 is
`bc2ead5f5f3561d38e92f3f7041b3a909133a1d999925373dddf7a174d295723`.

`digest-scope-proof.json` shows that only the Python corpus digest changes:
`6f08282f1f1dd5d2e362299fcd1997097e605ccb08b460e1684f895530bc898f`.
The Rust, SQL DuckDB, SQL PostgreSQL, R, Axon and CDL report digests remain
unchanged. Fresh Python conformance is captured outside the checkout at
`/tmp/oba-vpacc-shallow-checkout-fix-proof-20261215/python-conformance.json`.
No generated portal content or native scientific source changes in this fix.
These rules remain educational reference screening logic, not commissioned controls.

The actual shallow-checkout proof clones source commit
`605ce7f96100043441947de7ea8229cb34495346` with `--no-local --depth 1
--single-branch`. The clone contains exactly one commit. `git cat-file -e
65e3d8c5e6def3cd20af3f0bc415d891ec4498a5^{commit}` fails with exit 128 before
and after testing. The previously failing test passes there, and all 21 tests
in its owned module also pass. The clone remains clean, with no history fetched.
`shallow-clone-proof.json` preserves commands, commit identity, absence checks
and results. Original terminal logs are losslessly archived with the explicit
raw/archive SHA256 mappings in `verification-receipt-locations.json`.

Validation commands include:

```
uv run pytest packages/python/tests/vpacc_metadata/test_vpacc_contract_corrections.py -q
uv run pytest packages/python/tests/vpacc_metadata/test_vpacc_contract_corrections.py::test_explicit_typed_route_preserves_numeric_text_and_csv_preimage -q
uv run ruff check packages/python/tests/vpacc_metadata/test_vpacc_contract_corrections.py
uv run ruff format --check packages/python/tests/vpacc_metadata/test_vpacc_contract_corrections.py
uv run python scripts/check_types.py
uv run python scripts/check_file_length.py
uv run python scripts/check_links.py
```

Ruff, formatting, explicit maintained-source type checks (zero errors, 11 existing
ignored checks), global file length and global Markdown links all pass. No full
Python or repository suite was rerun. The complete first hosted failure remains
preserved independently from the successful focused checks.

Fresh Python conformance passes 2,810/2,810. The external report SHA256 is
`c0590183f286285ba1a476c4cd72df4f851fcec35e2e3d4ecaf223e6f0941486`.
`python-conformance-proof.json` pins that report path/hash, confirms its digest
matches the final worktree, and maps the complete log to its gzip archive.
`change-scope-proof.json` records the single changed Python test and confirms
that the original VP production worktree remained clean at
`8cbfc59b922e57c4aade4299eb2ed449818dfb72` during this isolated correction.
No remote branch or hosted CI was changed by this work.
