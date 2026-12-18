# OCL three-member historical custody — SOURCE/DATA CLEAR

Read-only review of `ocl_metadata_custody.py`, its schedule custody exception,
fixture-copy dependency addition and `test_ocl_historical_custody.py`. No project
helper, validator, test, evaluator or build was called; Root was not edited.

Independent byte/Git checks confirm exactly three members. Each preserved before
body equals both the original schedule protected-preimage SHA and the exact
parent-of-7e5a3870d Git body. Each after body equals both the current file and the
exact 7e5a3870d commit body. The proposal's raw SHAfa913a22… locks that lineage;
the original protected inventory remains unchanged. Evidence is in
`check_data.py` / `data-receipt.json`.

The helper requires the pinned complete three-entry index and all six exact
witnesses before granting any exception. It accepts only a named member, its
exact historical original SHA and exact current afterimage. Missing/aliased
current or witness paths are rejected by the existing safe-file reader. Other
paths, unknown original hashes, modified notices/license/crosswalk content and
same-value whitespace changes remain rejected. An unchanged original file needs
no exception and remains handled by the older digest guard.

The schedule change is one additional exact-metadata predicate in the existing
protected-file chain. It does not replace earlier guards, rewrite any historical
pin, normalize arbitrary global content, alter SQL/R12 card/schema custody, or
imply rule/scientific/standards equivalence. The fixture copier includes the
authenticated seven data members and helper source; its existing R12-helper copy
supplies the safe-file implementation. No fallback or ancestor borrowing appears.

Tests meaningfully cover all three exact transitions, wrong original SHA,
before/current/after/index mutation, missing/current alias and unknown path, plus
the actual schedule-history guard. This is source/data review only; it is not a
claim that I executed those tests or the full card gate. It resolves the stated
historical metadata lineage in source, separately from SQL admission and from
the parent's later full-validator evidence.
