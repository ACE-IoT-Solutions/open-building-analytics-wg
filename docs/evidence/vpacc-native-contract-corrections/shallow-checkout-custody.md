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
