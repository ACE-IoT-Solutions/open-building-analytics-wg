# Schedule/runtime installed artifact verification

A fresh Python 3.13 wheel built from the final sdist passes 3,405 cases through both loaders and includes all 116 exact card bytes. Its wheel is byte-identical to the prior tested wheel; the final sdist incorporates the test-name and isolated-context corrections. Original receipts and artifacts remain in the archive.

The extracted Rust 1.85 core passes all 3,405 cases. A separately packaged, extracted and cargo-installed CLI passes the same complete external corpus, all catalog descriptions, 70 direct RESET/TRIM cases and all 525 schedule/runtime JSONL requests. The JSONL projection changes only formatting CR/LF outside strings into spaces, preserving numeric tokens and invalid token boundaries; its five tests pass.

The real JS/WASM binding was built from its extracted crate against the exact extracted core. It passes all 525 full schedule source envelopes and two availability-first poison controls, plus 355 economizer cases, 42 fresh-parameter comparisons and 54 priority controls. The receipt records the separate toolchain and artifact hashes. This binding is an installed-artifact proof, not the portal production WASM.

All three Rust archives were checked against current authored package bytes. The archive retains initial packaging/harness failures, original and final Python artifacts, actual outputs, build logs and checksums. Later source changes require renewed source checks; these local results do not establish hosted CI, public deployment, performance or registry publication.

After the final reviewed RESET source merge, new extracted Rust core and installed CLI each pass all 3,405 cases. Direct CLI passes 525 schedule requests and 70 RESET cases. A newly extracted JS/WASM binding passes all 525 schedule envelopes and economizer/priority guards. All three crate payloads match current source. The [later receipt](post-optimization-receipt.json) preserves these actual artifacts and initial packaging-output-path harness failure; earlier artifacts remain historical.
