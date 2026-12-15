# Retained-JSON F7 artifact admission

This integrates source1349f515 into F7 and merges main3b8ad156's chart labels. The
[first hosted failure](../release-current-20261215/hosted-web-first/README.md) remains complete:
210/211 browser checks passed, ECON-3 p955.9ms failed the unchanged5ms gate. The
[transport review](../economizer-retained-json/README.md) preserves attribution, the single
quiet before/after pair and original measurements. No unchanged cohort was retried here.

The [acceptance](acceptance.json) and [checksums](SHA256SUMS) describe23 files plus checksum
manifest at `/tmp/oba-f7-retained-artifacts-20261215/artifacts`, built from clean source
276b2fc56cb5601c08fa407dd8245718e98f972c. Kernels/cards/vectors, parameters, profiles, sampling
and budgets stay unchanged. The new WASM class owns immutable source JSON; each call parses
fresh lexical parameters and performs the complete original native evaluation. Raw request
downloads are freshly framed from current parameters and original history/binding/weather.

The normal Rust run passes2,737 cases; its changed global digest includes WASM source. Core
and CLI archives remain byte-identical and pass complete source/normalized-metadata/lock guards.
The new extracted binding builds against the verified core on Rust1.85/wasm-pack0.15.1. Actual
browser JS/WASM passes355 independent cases with direct/retained raw results and full errors
equal,42 fresh-parameter and54 typed-priority comparisons, and110 descriptions. Lexical fragments
reach both APIs without intervening JavaScript numeric reserialization. Prior96 packet guards
and raw-request-download browser proofs remain preserved.

Other package artifacts are retained only when source, JSON/data, metadata, version and notice
inventories match. Python additionally passes a complete fresh sdist→wheel reference comparison.
A JSON-only adversarial control rejects package reuse despite an unchanged runner digest.
All28 release controls pass. Matrix coverage remains285 verified/309 unimplemented/66 not
expressible with110 cards. The current matrix/seven-report archive update cross-package context;
retained package receipts preserve their original runtime scope.

Repository lint/types/links/length, Rust fmt/clippy/tests, actionlint,71 web unit tests, web types,
lint/format and production build pass. One boundary-check invocation used an incorrect Python
filename before the actual JavaScript checker passed; its invocation record is retained. A
focused test type annotation was corrected before release tests ran. No failed native/browser
result was changed. No additional timing cohort, tag, publication, settings change, merge to
main, deployment or remote release dispatch occurred in this recut.

New-source hosted CI is required before Root review/merge. Ordinary `publish=false` release
workflow dispatch remains after default-branch registration. External registry/r-universe/
trusted-publisher prerequisites remain pending; F7 and the full workplans remain incomplete.
These are educational reference screens, not commissioned controls.
