# Isolated R conformance context closure, 2026-12-15

The isolated R container check now copies `conformance/vpacc.py` and both rich hand
expectation directories into its disposable context. It compares the complete root
and copied R corpus digests before building or starting a container. R native rule
implementations, runtime pins, cards and golden expectations are unchanged.

The first integration failure is preserved in full as
`_generated/ci-job-152915243514.log` from
[CI run 49644263166](https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/actions/runs/49644263166),
job 152915243514. All backend jobs passed; aggregate conformance rejected the stale
R report. The exact old embedded copier reproduces the omission: copied corpus
`b4fb94143c2683c9495d0301226570a27c21fb0d452e1ce69969f66dd4315c56`
differs from the full root corpus
`eea27526284b1b12fb0c032ded10685a6141de56cd7062201d8a486bf923fc73`.
The corrected embedded copier yields the full digest exactly.
The actual first failed CI artifact 16930082513 contains `r.json` with precisely
the old copier's digest and all 1,418 native cases passing. Its original ZIP,
report bytes and SHA-256 match receipt are preserved, directly binding this
reproduction to the observed failure.

`context-proof.py` extracts and executes the old and corrected embedded Python
programs. It then removes and separately changes a rich hand JSON file in a
disposable corrected context. Both mutations trigger the actual digest guard with
`Isolated R context omits or changes conformance inputs`. Restoring the copied
bytes restores digest equality. No real golden input is modified. All exact
programs, mutation outcomes and error output are retained in `_generated/`.

Both actual `packages/r/container/check.sh` invocations use the pinned R runtime
images, capped containers, copied source, and no network in the acceptance
containers. Their complete fresh reports and rich observed outputs are archived
losslessly; large files use deterministic gzip. The acceptance logs include
tests and lint, installation, utilities, provenance mismatch probes, card drift,
conformance, observed output capture, source tarball build and R CMD check.
`receipt.json` records checked counts, digests and full output comparisons with the
prior pinned runtime evidence. Earlier reports serve only as regression evidence.

This closes the isolated context omission; it adds no executable R VPACC capability.
R remains at 31 native rules and 1,418 conformance cases, with VPACC metadata marked
`not_implemented`. The rules are educational reference screening logic, not
commissioned controls.
