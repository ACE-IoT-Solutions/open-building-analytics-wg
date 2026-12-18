# F2 CI dependency source review — CLEAR

Read-only review of exact Root working diff and new checker/tests; no workflow,
scientific inputs, runtime jobs or tests executed by this reviewer.

Conformance now needs changes/cards and all7 language/web jobs. With successful
changes detection, always() admits the dependency guard even after failure or
cancellation elsewhere. Guard rejects every result except success, or skipped
for a language job on pull_request with that exact job's path output string false.
Failure/cancelled never qualify for the skip exception; cards/changes never do.
Missing/malformed context and missing/unknown results fail closed. A failed
changes detector skips the conformance job itself, so no producer runs there.

The guard precedes tooling setup/report downloads/make conformance; failed guard
stops normal subsequent steps, and report upload has no always()/continue-on-error
escape. Existing source-level control tests exercise all required failure/
cancellation/unexpected skip cases, non-PR skip rejection, unchanged-PR-only skips
and workflow wiring. No path filter exception was broadened by this diff.

SQL now includes .github/** and Makefile like all language filters, and dispatches
on its own sql output or every non-PR event. Its job provides PostgreSQL DSN to
make sql and portability checks. Makefile sql includes both SQL test groups plus
DuckDB producer; conformance still runs SQL portability. Scope is dependency
propagation/these path fixes, not an executed GitHub run or independent validation
of all downstream language acceptance claims. Existing reported49/actionlint/
quality results are supporting author evidence, not reruns by this peer.
