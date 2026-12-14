# R installed-source provenance guard

The selected source tree must match the installed deterministic file/function/card manifest. Actual loaded function bodies and installed card bytes are checked, and the actual executing `Rscript --file` bytes must match the embedded CLI. Missing or differing origins fail before report output. The corpus is also checked for changes during evaluation.

The manifest is metadata only. Existing native M1 predicates and all canonical expectations remain unchanged. Digest is now 59dff634ad606598a5a5c3c1b1fc44d8d0f3c60eb03fcad71aa0d22fa87dbd03.

R 4.6.2 and 4.5.3 each passed 71 literal golden cases, 19 test assertions, lint, packaged-card/manifest drift, eight negative origin checks, an identical external CLI copy positive check, and a loaded startup-profile shadow positive check. Both actual wrapper E2E package checks ended Status: OK, zero errors/warnings/notes. Current report only is proposed for admission; previous evidence is separate. Runtime images/versions remain the existing pinned check matrix.

Eight package files plus the current report are listed with hashes in `oba-r-provenance-handoff.json`. No predicates or public rule APIs changed. This is integrity checking for trusted local build artifacts, not a hostile-code sandbox or cryptographic software attestation.

Independent peer-review fixes bind actual verified namespace entrypoints and validate every runtime function lexical environment. The startup regression proves its profile loaded, in addition to proving its shadow entrypoints never ran.
