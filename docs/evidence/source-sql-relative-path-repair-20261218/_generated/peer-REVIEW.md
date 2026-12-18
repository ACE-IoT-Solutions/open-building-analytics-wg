# Ordinary source-SQL relative output path — source clear

The complete runtime diff is exactly one Path.resolve() call. Rule/backend
validation remains before filesystem access; existing-output refusal remains
before mkdir/request writing. Request and diagnostics paths and the child cwd
now share the same absolute directory, so changing cwd cannot prepend the
relative directory again. Already absolute destinations remain equivalent.
Original request bytes pass directly to save/subprocess without parsing.

The four focused route combinations cover schedule/fixed CLI families on both
backends, a relative path containing spaces, absolute request/diagnostic/cwd
agreement, exact1e309 andnegative-zero request lexemes, PostgreSQL-only DSN,
one child call, raw stdout/exit retention and overwrite refusal. The test double
checks routing/capture rather than invoking a SQL driver or fabricating rule
expectations. I did not execute these tests or any project helper.

Raw child stdout/stderr/exit still persist before result parsing. No request,
query, predicate, source/expected scientific value or result contract changes.
This clears the narrow documented bug, not arbitrary executable-token/path
configuration or full current normal conformance. The source/projection digest
change requires a fresh committed manufacture/current-route epoch, as the
proposal already states; the failed first epoch and partial prefix must remain.

receipt.json authenticates the current Root before/post and test bytes. Root
reported7 focused tests and quality checks; this review contributes independent
source inspection only. No Root files, native comparison source or frozen
packets were written.
