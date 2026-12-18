# CHW933 / sync / length-custody independent addendum

**SOURCE / METADATA CLEAR.** No concrete blocker found in the added scope. This extends, and does not overwrite, the earlier compatibility review.

Independently rehashed all933 actual authority members and compared whole old/current indexes. Only the `spec/roles/oba-roles.json` hash changes; all932 other rows, paths, row schemas and surrounding index fields are exact. In particular, the role row retains its original `{path,sha256}` schema. Both Python/Rust index and contract mirrors are byte-identical. The whole contract changes only authorityIndexSha256. Current contract `aa74e939...` and index `397851e6...` match the declared final values.

The two native gate pins and authority_v6 producer pins change only exact contract/index literals. The fourth CW consumer, sync_rust_package.py, differs from Git by exactly the new CW contract literal and the separately verified CHW contract literal; all loader, full-closure selection and mismatch behavior remain unchanged. No native helper or mathematical body changes.

The first failed recut script and intermediate are preserved. Independent JSON comparison establishes that the intermediate added only the erroneous `bytes` field on the role row, with the corresponding contract index hash. The corrected document restores the exact original index schema and preserves all other rows. This is retained metadata preparation history, not scientific failure or rerun.

File-length custody retains the exact same two canonical keys and executable AST. Only their exact current SHA values and explanatory comments change. The generated-path/whole-file SHA check, aliases of those generated paths, authored-source checks and all other length behavior are unchanged. No family-wide/path-only exemption is added.

`check.py`, `receipt.json`, command and first successful stdout/stderr retain all actual source/authority pins. Review used only stdlib AST/JSON/hash/Git/file reads. No Source/SDK imports, tests, builds, runtime probes or scientific calls were made. Existing installed/public/report qualification remains a separate future scope.
