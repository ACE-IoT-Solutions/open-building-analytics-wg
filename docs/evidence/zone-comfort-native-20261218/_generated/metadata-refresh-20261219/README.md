# Zone installed metadata refresh — 2026-12-19

The original installed-positive qualification remains immutable. A subsequent
terminal-setback integration updated three shared resources: the evaluation
profile registry, role registry and rule-card schema. Their Zone bundle copies
and four associated metadata/pin files were refreshed, while all other 68
Zone module files and the global SDK entry remained byte-identical to the
original evaluated artifact. The old qualification consequently rejected the
current contract hash, correctly identifying a source-ownership mismatch.

This amendment records actual fresh qualification of the current metadata:

- A complete wheel built directly from the checkout.
- A source distribution built from the checkout, then rebuilt into a wheel.
- Separate, fresh project-only installation targets for the two wheels.
- All 27 canonical cases executed through each installed public SDK API:
  54 actual calls, with complete typed19/bitwise comparisons against the pinned
  independent expectations and exact DataFrame/index/plot sidecar checks.
- Caller and weather frames checked for exact equality before/after every call.
- No warnings observed; direct and rebuilt artifact outputs agree exactly.
- Actual installed module/resource inventories agree with current owned source.

Raw actual values were pickled before comparison; constructor requests,
before/after inputs, explicit typed primitive results and receipts are preserved
as content-addressed gzip objects. Static report consumers verify compressed
and decoded bytes and never unpickle or import the scientific SDK. Receipt
hashes bind the code actually used for capture and independent comparison.
Wheels, source distribution and installed targets remain at the external paths
recorded in `refresh.json`; they are not copied into this evidence archive.

The new static adapter admits only the exact four-metadata-module and
three-resource delta. It cannot substitute another scientific implementation,
change closed source membership, omit a route, alter approved report rows,
change runtime identity or accept mutated caller data. The report's admission
digest is calculated after the receipt is frozen; no old report is restamped
as a new execution.

The original 37-case campaigns, stage/transport/weather checks, physical
negative controls and independent reviews remain historical qualifications of
the unchanged owners. This refresh does not claim to have rerun those broader
campaigns or supplied new independent human review. Global `run()` capability
remains unavailable; this evidence applies only to the named Zone profile.

Reproduction uses `uv build --package open-building-analytics --wheel`,
`uv build --package open-building-analytics --sdist`, and `uv build <sdist>
--wheel`, each with a fresh output directory. Install each wheel using
`uv pip install --no-deps --target <fresh-target> <wheel>`, then invoke the
repository interpreter with `-I scripts/zone_comfort/qualify_capture.py
<installed-target> <repository-root> <fresh-capture-directory>`.
`scripts/zone_comfort/refresh_archive.py --work-dir <campaign-directory>`
archives the two completed captures and refuses to overwrite existing evidence.
