# FCU source-only handoff and custody

`spec/unitary-native/fcu-v1/source-only-manifest.json` is a closed allowlist. Native
authors receive only listed bytes plus that manifest, never a checkout containing
answer fixtures. The handoff archive includes no expected vector files, operational
answer JSON, projector, evaluator, answer-bearing manifest or worked arithmetic.
Root retains the archive hash before independent candidates start.

The five-record registry projection is a lossless literal selection, not evaluated
logic generation. It retains original equations, stage/role/parameter annotations
and references. Original reviewed source witnesses are identified by exact SHA256
and section, but are not implicitly included in the packet. Independent reviewers
can inspect the originals separately; native authors use this complete original
contract and the selected definitions. New schemas and controls are not evidence
that any runtime implements the policy.

Explicit redaction ledger:

- All existing `rules/*/*/vectors/*/expected.json` and original candidate/control
  answer records: excluded entirely; no parsing or answer inspection performed.
- Operational-witness JSON, correction JSON and hand answer-bearing manifests:
  excluded entirely. Reviewed prose contract/addendum supplies policy by section;
  its actual truth arrays and summaries remain solely with independent replay.
- Source proposal and historical hand-basis/notes: not copied wholesale because
  worked arithmetic may disclose oracle values. New `fcu-science.md` restates
  scientific rules without worked outputs; selected registry formulas remain.
- Canonical semantics/operating-state documents: not copied because they contain
  worked examples and different family defaults. Only the explicitly inherited
  independent-bank numerical policy is restated with an exact section/hash witness.
- Source projection tooling and all implementations: excluded, even where a helper
  is described as presentation-only. New definitions are static metadata only.
- New hand transport controls: retained separately for independent review/replay;
  excluded from the native author packet, including their refusal expectations.

Baseline is main19f9d2c. The freeze adds files only: it changes no scientific registry,
role/source row, schema branch, card, capability, 470 condition fixtures, 155 operational
controls, clock refusal, expected value or implementation. Git's baseline diff and
source witness hashes establish this scope without reading expected answers.

Candidate sequence: independent source/transport peer first; blind Python and Rust
authors freeze implementations; separate replay peer projects existing literal
inputs into the native ABI and qualifies every old truth/summary plus new hand
trace controls. The old pedagogical allMeasurementWindowSeconds expands only in
that external adapter. It never becomes a native universal measurement bank.
