# Local build verification

At source checkpoint `075cf18d`, fresh Rust/WASM compilation and the production
portal build passed. Schema types, browser domain boundary, Vue types, ESLint and
Prettier checks passed. No new worktree was created; available space was 190 GiB.

The full `make web` target stopped at one of 149 Node tests: 148 passed, while the
economizer requirements assertion expected verified evidence and received failing
stale evidence. The shared provenance collector changed to include the seven R
screening resources, invalidating prior reports. Fresh reports are required before
that assertion can pass; the test and report digests were not weakened or restamped.
Later browser stages in that target did not run. A separate `npm run build` passed.

The generated stale-evidence snapshot and binary patch are retained at
`/tmp/oba-local-build-recheck-075cf18d-20261217`. Exactly twelve generated public
paths were restored to their original checkout bytes after recording this result.
Production dist and WASM outputs remain local. This verifies local compilation,
not completion or publication of the original workplans.
