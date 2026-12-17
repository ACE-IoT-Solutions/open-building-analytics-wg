# Applied shared metadata update

The exact reviewed R17/APAR schema allowances and two CHW notes paragraphs are
applied. Their allowances do not activate R or Axon capabilities. The CHW notes
now describe the qualified Python/Rust aggregate profile and retain the separate
unavailable global/sample interfaces and other language profiles.

The new CHW contract is 73103ee1 and authority index 61da248d. Exactly two of the
same 933 immutable members changed: the schema and notes. All requests, expected
outputs and native calculation sources remain byte-identical. Four snapshot
copies and six unique contract pins were changed as reviewed. The old cc838/d216
contract/index and every old resource byte remain preserved; the 933-member
archive was independently reread, checked for safe unique regular members, and
compared against every original hash. Its SHA256 is
89d28a7d336bcc15879b37c2483b9de3594826d3444682b1561ca75c7dff2e26.

All 18 joint/historical metadata tests passed against the applied v2 source. The
existing CHW scope first produced 70 passes and one missing-ledger-key failure.
Restoring the existing allLiveCapabilitiesNIM field fixed that test; its corrected
run passed. No evaluator or expected value changed for this correction. Both
first and corrected logs remain verbatim. All 118 cards validate, generated types
and the Rust bundle are current, and strict Rust 1.85 workspace Clippy/formatting
pass. Actual R generation/check found no package metadata delta: 415 functions,
118 catalog cards and 62 available implementations remain unchanged.

This is a source/metadata checkpoint. Old installed SDK proofs and saved reports
retain their original authority epoch. Fresh installed artifacts, physical
preaccess, current normal conformance and compiled WASM/browser verification are
pending; no report or artifact hash was restamped. The rules remain educational
reference screening, not commissioned controls.
