# PR43 CI followup

The original handoff at commit `1d9cfa3f` and manifest `90610f` remain historical and unchanged.
CI 49494080468 found two verification/artifact issues before the affected jobs could finish:

1. Review-table HTML/CSV/source-status artifacts still contained the pre-registration six-card
   hashes. Regenerating them preserves all reviewer identities, statuses and scopes. The next
   cards check also exposed the generated rule index's six old revision numbers; the existing
   index generator updates those six entries only. These artifacts derive from card data,
   not a self-referencing Git commit.
2. The Source15 SQL oracle test selected every Open-FDD directory. With six newly registered
   ordinary screens, this selected 572 cases instead of its fixed 413. It now enumerates only
   fc1 through fc15, asserts those exact 15 folders, and retains both the 413-case count and
   unique case identity assertions. The original 369 plus separately frozen 44 expectations
   remain unchanged. The six-screen corpus is tested by its separate fixed-profile harness.

The first local SQL run was invalidated by an author orchestration error: an additional
membership assertion was written while that run was active. The runtime source guard
correctly refused the changed package bytes. That failed run is preserved separately, with
no numerical discrepancy attributed to it. The final run holds the selector file unchanged.

No fault predicate, renderer, clock primitive, parameter rule, SQL template, card, source
input or expected result changes in this overlay. The SQL test file is provenance-bound,
so both SQL reports and derived portal/matrix artifacts must be refreshed. The package-local
SQL suite is explicitly included by `make sql`; it is outside the default root pytest paths,
which explains why the earlier 7750-test run did not detect the collection selector issue.

Raw first CI logs, local failed/accepted gates and the final scoped receipt are retained here.
No ongoing CI jobs are cancelled, and this branch is not pushed until Root coordinates its head.
