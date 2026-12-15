# Historical test report status

The previous report was an unreviewed historical narrative. Its original bytes
are preserved in [the C8 evidence archive](../evidence/legacy-c8-reconciliation/legacy-docs-before.zip),
with document hashes in [original-documents.json](../evidence/legacy-c8-reconciliation/original-documents.json).
The report did not provide a pinned test command, environment, commit and raw log
supporting its counts, runtime, alarm-reduction or deployment-readiness assertions.
Those assertions have been removed from this maintained copy.

Legacy tests provide regression evidence for historical implementations. They do
not establish a physical diagnosis, independent conformance coverage, calibrated
confidence, absence of false positives or readiness for field deployment. Passing
tests do not resolve a skipped test or replace independent expected vectors.

The historical implementations retain their original units and behavior. They are
educational reference screening logic, not commissioned controls. Source-equivalent
replacement decisions and remaining work are recorded in the
[C8 reconciliation audit](../evidence/legacy-c8-reconciliation/review.md).

A fresh, scoped legacy test execution is recorded with the C8 audit, rather than
being attributed to this historical report. The existing legacy modules remain in
place until their replacements, independent vectors and compatibility migration
are reviewed. C8's empty-legacy-directory M5 acceptance is still pending.
