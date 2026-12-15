# F7 prepared-input artifact follow-up

F7 merged the exact Native ba95 prepared-input implementation. The original packaging159-pin freeze, later transport proofs and prior CI failures remain historical snapshots. No predicate, numerical policy, card or frozen expectation changed.

The newly packaged core and CLI both identify committed d419 source. The extracted core passes all 17 self-contained Cargo tests on Rust1.85. An external consumer evaluates all 1,769 frozen native cases with strict field comparison and all 81 metadata objects. For every 351 APAR case, it evaluates both raw and PreparedAparInput APIs and compares the complete serialized outputs before returning the prepared result for frozen-field comparison. All outputs retain the prior byte hash. Deliberate missing/modified registry artifacts still fail;22 unavailable IDs reject before bad input.

A fresh extracted CLI was installed on Rust1.85 against an explicitly labeled local extracted-core patch. All81 descriptions, an APAR case and unavailable-before-input guard pass. No registry publication occurred. The first locked CLI package attempt failed on the patch lock adjustment; a following stale-archive installation was detected by its old VCS pin and is discarded as a current-artifact proof. The corrected attempt deleted the old generated archive, required package success, restored authoritative Cargo.lock, and installed the fresh committed-source archive.

Affected validation passes24 package controls, 109 workspace Rust tests, strict Clippy, formatting, explicit Rust1.85 all-targets, types, bundle equality and authored lengths. The actual normal Rust report passes 1,769 cases. The six other reports remain byte-identical and all seven current digests match; the rebuilt matrix has 81 definitions and 227 verified cells. Generated catalog provenance was refreshed.

No additional F7 full-browser, timing, R, SQL, CDL or Axon run is claimed. Root separately rebuilt and checked the prepared WASM and unchanged timing cohorts. Existing browser receipts retain their original source scopes. Current exact-head CI and coordinated merge remain pending.
