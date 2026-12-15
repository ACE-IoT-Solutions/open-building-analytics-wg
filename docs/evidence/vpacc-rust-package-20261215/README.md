# VPACC actual packaged Rust acceptance

Fresh core and CLI artifacts pass against the exact shared source snapshot at HEAD
852a3a98949d4cc8cc08b5e4cb0066ede2ce0ad1 plus its current uncommitted production overlay.
The snapshot contains110 cards and91 native targets in each of Python and Rust. Its
11647 frozen input files and complete payload inventories identify actual bytes; HEAD
alone does not identify this overlay. The source-bound Rust corpus digest matches the
shared source exactly:442c8f6d1aeff8d799bd754dd19d7b4a632fe78ca0d09d6fbb6bba88d5119e7b.
No input drift was observed at final verification.

The actual extracted core passes51 packaged tests and2810 external public-API cases,
with all110 metadata objects exact. Cases include73 full-rich VPACC canonical histories,
355 economizers,351 APAR and454 AirCx histories. The additional12 independently frozen
VPACC supplemental histories pass the same actual extracted public API. All85 actual
VPACC outputs validate against the native result ABI, including required error paths.
The independently frozen rich hand authority owns comparisons through conformance/vpacc.py;
helpers transport JSON and contain no detector arithmetic or output-derived expectations.

Actual bundle tamper controls reject changed and missing metadata; restoration builds
successfully. Existing public guards pass19 unavailable-before-input targets,2 typed
Source parameter refusals,17 completed-window batch guards,6 economizer batch/configuration
guards and the binary64 round-trip control. No expected value or native implementation
was changed to obtain these results.

The actual extracted CLI crate was cargo-installed against the actual extracted core,
then run outside the checkout. All110 list/describe objects and all2810 external fixture
cases pass. Additionally the actual installed `vpacc` command produces complete rich
outputs for each73 canonical and12 supplemental histories, with exact comparisons.
External fixtures contain only data/metadata; runtime kernels/catalogs belong to the
installed artifact. Native source or helper modules are not loaded from a checkout.

All261 core and18 CLI archive members are independently inventoried. Every authored
payload is byte-exact to frozen/current source, including non-Rust files, VPACC modules,
bundle JSON/cards, NOTICE, README, build scripts and original Cargo manifests. Generated
Cargo manifests resolve workspace package fields and dependency definitions exactly;
Cargo-generated locks preserve exact source package identities/checksums and only trim
unused feature dependencies. Generated manifests/locks are separately pinned. This is
stronger than checking only Rust source extensions.

Rust1.85.0 is selected through explicit RUSTC/RUSTDOC and its toolchain bin PATH, with
CARGO_HOME=/tmp/oba-fc06-cargo-cache offline. The preserved cargo185.sh helper was used;
no `+1.85` argument was passed to a selected Cargo binary. CLI offline lock resolution
occurs only in a separate exact-source staging copy. Local caffeinate-i wrappers prevented
idle sleep without global configuration changes. No quiet timing or browser work occurred.

Core archive SHA256:5facb64e71d4c4c50591d4863ff391e2872ebb276a99c04956057c73bd4af7c5.
CLI archive SHA256:68ded4f20e681b49d39b1334148a5c19b7b171e93da4a95d1387af362df76542.
Installed CLI SHA256:2156d5b1ad746e76d614419fdfce20acd85d897ad85672b0e2a4089a96b398e0.
Full2810 actual stream SHA256:3e5e7334ce72887f602258632099dc6a48e81f93b123216778e0acba931164dc.
Raw requests/actual outputs are preserved in deterministic gzip with original SHA pins.

All first functional runs passed; first logs remain unchanged. Full external archives,
consumer targets and installed binary remain under /tmp/oba-vpacc-rust-package-proof-20261215.
No native/math/card/expected/provenance edits, helper corrections, main changes, publication
or report-output mutation were performed. Only this additive evidence directory is staged;
other workers' existing staged changes remain theirs. No shared commit was created.
