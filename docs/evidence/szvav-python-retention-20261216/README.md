# Python SZVAV completed-history retention

Source baseline: `7b25a56d8b9e32035899848747500ba099913122`.
This change is Python only. It independently implements the reviewed bounded-history design;
no Rust optimization was inspected. No cards, classifications, public capability declarations,
expected values, source witnesses, or SDK package copies changed.

Before each row's cuts, completed held tuples expire only when their original end is at or
before the existing `t - window` boundary. Deques permit front removal without shifting.
Crossing tuples retain their endpoints and chronological position. The temporary within-row
partial interval, overlap/coverage tests, scale selection, accumulation and division remain
unchanged. Nonfinite cutoffs retain the existing comparison behavior. Transitions expire
only at `timestamp <= t - 3600`; original baseline, previous state and resets remain separate.
Full output storage remains proportional to rows; this is not a timed benchmark claim.

The pinned prechange runtime fixture and 38 regression tests exercise all253 hand cases
and bounded adversarial histories, including exact expiry, crossing/fractional windows,
zero/huge/nonfinite windows, current missing, proof/gap/state resets, extreme arithmetic,
signed zero, fractional internal cuts, dense transitions and independent hour warmup.
The independent253 expected envelopes are also compared with exact binary64/signed-zero
numeric equality; the frozen runtime comparison is regression evidence only.

`large-results.json` records all36 complete envelopes (18 recipes at 2,000 and100,000 rows)
from the independently frozen authority in `/tmp/oba-szvav-large-hand`, commit
`873a3dcd9918989709d53dd833abef7b4ecc55b6`, reviewed separately in
`/tmp/oba-szvav-large-peer/docs/REVIEW.md`. Every object key, array element/order/length,
boolean/string/null kind and numeric binary64 bit pattern including signed zero was compared.
All36 firstMismatch fields are null. Request, expected and actual hashes identify full JSON
bytes; expected/actual hashes can differ from integer/float JSON spellings while numbers
match exactly. The original source100k attempts remain INCOMPLETE in
`/tmp/oba-szvav-large-native-replay-20261216/python-first-large-incomplete.json`;
they are neither mismatches nor passes. Nothing replaced those original receipts.

These are educational reference screening rules, not commissioned controls.

Validation: Python3.13.14 in isolated uv environment
`/tmp/oba-szvav-python-retention-env` (editable package points to this worktree).
Full Python suite:6371 passed,5 skipped. Focused retention suite:38 passed.
Native SZVAV profile conformance:253/253. Ruff check and format check pass across
packages/python; isolated pyrefly reports0 errors (11 existing ignored).
The repository authored-source500-line validator passes. Full-suite skips are
reported as skips, not new conformance evidence. Logs and full conformance report
are retained alongside this receipt; the generated full conformance report is
[`_generated/conformance.json`](_generated/conformance.json).

The Makefile Python mutant check also exits0 with no survivors; its full log is retained.
