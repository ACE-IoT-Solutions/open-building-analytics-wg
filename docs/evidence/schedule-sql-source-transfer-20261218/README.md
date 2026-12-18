# Qualified schedule/runtime source transfer

All 28 source/resource files from `schedule-sql-20261218-native-freeze8` now have
their exact paths under `packages/sql/schedule_runtime`. Every byte matches its
frozen source ledger and the corresponding retained portable-archive member.
`transfer.json` records the hashes, sizes and source locations. No existing file
was overwritten. Prototype build tools/declaration and generated installed cards
and manifests remain separate; the production producer must project their actual
retained resource inputs explicitly.

The first copy setup incorrectly counted the already-included occupancy resource
twice and stopped before writing source files. Correcting only that count allowed
the exact 28-file transfer. No evaluator or database ran for this move.

Ruff lint and format checks pass for all 12 transferred Python modules. Explicit
Pyrefly checking using Python 3.13 reported 20 errors involving nullable inference,
nonreturning refusal helpers and the JSON string scanner type declaration. These
original bytes remain preserved in this transfer commit; type corrections belong
to the next change and require their own source review.

The [private installed proof](../schedule-sql-private-native-parent-20261218/README.md)
remains dated to its actual artifact and source. This checkout has no newly built
production artifact or admitted capabilities. SQL reports predate the source
transfer; coherent twelve-rule integration and fresh qualification remain open.

The later correction now passes explicit Pyrefly checking of all 12 modules.
Five files add nullable transport types, nonreturning refusal annotations and
identity casts after existing checks. The clock helper explicitly returns its
nonreturning callback on each rejection path. Its only actual caller supplies
`Admission.refuse`, which always raises the unchanged protocol refusal. The saved
AST inverse verifies the complete preimages after stripping only those type forms
and the explicit nonreturning callback returns. No query, clock arithmetic,
predicate, parameter conversion or output logic changed. This source-only check
does not qualify a newly built artifact or replace the dated private proof.
