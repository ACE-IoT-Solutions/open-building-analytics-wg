# Added portable archive and old31 review

CLEAR for this added saved-only scope. The prior 4bd351 review remains unchanged.
I streamed the exact 65,740,452-byte archive SHA256
774d834640218d7e9621c1049246141dc30305d5e9fd010d683dd5c93633df42.
All 148,275 payload members are safe unique regular files; every size, mode and
SHA256 matches the exact embedded/external ledger (419,044,740 payload bytes).
The separate authority namespace contains all 1,311 original preimages.

I read the entire 4bd to 4fb source diff. Its two Python harness changes add an
explicit APAR metadata repository for the existing isolated canonical input-only
mode; normal APAR routes still require their full selected mirror. No native
predicate, arithmetic, clock, bank or scientific expected changes occur. The
preserved first72-pass/one-failure log identifies the absent APAR card lookup in
the old canonical-only fixture, followed by the actual corrected73-pass log.

I independently derived 31 active old Axon rule IDs and 1,418 unique case IDs from
the archived physical cards/vectors and matched the complete normal report:
all pass, empty differences, level2, no APAR claim. I checked the archived report
hash, actual compiled library hash, all library source witnesses and matching
image witnesses. Native executions and pytest/compiled utility checks are author
evidence; I did not rerun them or regenerate scientific expected values.

The archive retains the utility0/0 missing-input setup, two pre-copy launcher
assertion failures, and finalizer return-shape error as well as their corrected
results. My first archive checker incorrectly limited buffered ledger bytes to
2MB; it stopped on embedded-ledger equality, with original source/log retained.
The corrected checker buffers that ledger fully and passes without extraction.
This is a reviewer setup correction, not archive/candidate corruption.

Year0000 remains open, the historical compiler/count-stderr capture losses remain
explicit, and production APAR cards remain NIM. This added review grants no
admission or timing claim. See archive-receipt.json, old31-review-receipt.json and
both verifier sources/logs for exact scope.
