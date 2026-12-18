# Conformance CI dependency gate

The F2/S7 workflow previously depended only on the path-filter job and R, Axon and
CDL. A Python, Rust or SQL job could fail while the conformance job independently
succeeded. SQL also lacked the workflow and Makefile path triggers used by the
other language jobs.

The conformance job now waits for cards and every language job, including the
portal. Its dependency guard rejects failures, cancellations, absent results and
unexpected skips before running producers. Only a skipped language job whose
path filter explicitly returned `false` on a pull request is accepted. Push,
scheduled and manually dispatched runs require successful language jobs. SQL
now includes `.github/**` and `Makefile` in its path filter.

The 49 focused tests cover every dependency's failure, cancellation, skip and
missing result, all four event types, unchanged-path skips, invalid contexts and
the actual workflow wiring. Actionlint, Ruff, formatting and Pyrefly also pass.
File-length and relative-link checks pass. The local receipt and individual
command logs are in `/tmp/oba-ci-dependency-gate-20261218`; the small receipts and
logs are retained in `_generated/` here. A read-only matrix rebuild with all
seven ordinary reports and eight profile reports passed. Its scientific content
matches the delivered matrix exactly; only build provenance differs.

Nine additional checks exercise the actual card-validator command in isolated
temporary corpora: the intact FC01 card passes, removing all its vectors fails,
and removing each of the seven minimum vector kinds individually fails. Each
mutation starts from a separately validated intact copy. No real card or golden
was changed, and no numerical implementation was called. These tests also pass
Ruff, formatting and Pyrefly; their separate receipts are retained here.

The `/root/schedule_reports_current` agent independently reviewed the exact
workflow, dependency guard, 49 dependency tests and Makefile source. That source
review found no blocking issue; it did not execute GitHub Actions or repeat the
author's tests. Its exact file hashes and review are retained in `_generated/`.

These are local execution and workflow-source checks. They do not establish a
remote GitHub Actions run, actual runner cancellation behavior or the full F2/S7
acceptance. Scientific code, cards, vectors and report bindings are unchanged;
no detector or upstream oracle was rerun for this change. The original six-plan,
257-feature scope remains open.
