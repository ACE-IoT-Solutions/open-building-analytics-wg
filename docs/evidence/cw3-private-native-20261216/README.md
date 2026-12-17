# Private native condenser-water kernels

Handwritten Python and Rust implement CW-APR-1, CW-FAN-1 and CW-OPT-1 as source-unit
aggregate folds. They reuse native PostgreSQL numeric/microsecond primitives, with
separate handwritten proof priority, tuners, predicates, OPT startup and confirmation.
No upstream evaluator, foreign rule engine or metadata AST performs candidate math.

The first Python run passes all 68 original cases. The first Rust composite also
passes all 68 complete group/NUMERIC-string comparisons and the expected22003 error.
A subsequent Rust refinement rejects duplicate names in the typed ordered tuner
list; its complete 68-case rerun also passes. Original source and expected bodies
were not changed. Source group order is unspecified; full keyed groups are compared.
Native human error messages are retained but not equated to PostgreSQL server prose.

These are private typed kernels, not public availability or installed qualification.
Python accepts typed Row objects; Rust compiles its candidate only under cfg(test).
Rows contain exact integer UTC microseconds and eight finite source-unit numeric/null
cells, with unique clocks per nullable/text equipment. Groups sort independently and
return atomically. Public bindings, raw JSON/CSV, SI adapters, streaming, worker and
capability activation remain separate work.

Both ports compare directly to the independently observed
[original source packet](../cw3-source-intake-20261216/README.md), not each other.
Additional empty-case assertions prevent input errors masquerading as empty success.
Scoped Ruff/format, Pyrefly and Rust1.85 strict workspace/all-target clippy pass.
Initial static findings were a test lambda style warning and a JSON-envelope type
inference error; fixes changed neither native arithmetic nor expectations.

Independent review found two additional boundaries. Four later original-only SQL
controls confirm that fan0/just-below0.5 and NULL avoid an otherwise overflowing
APR subtraction on PostgreSQL17.12; fan equality0.5 executes it and raises22003.
Both native ports pass those four complete-output controls without arithmetic edits.
This is an observed pinned-backend result, not a universal SQL AND-order guarantee.

Python additionally accepted surrogate codepoints in typed source keys. Four
invalid-key controls initially failed, while existing NUL rejection and a valid
JSON-pair-to-scalar case passed. Explicit scalar rejection fixes all six controls.
An independent original SQL query accepts the decoded rocket scalar key; Python
and Rust preserve its complete group. Direct typed surrogate pairs are rejected,
while a JSON escape pair decoded to one scalar remains valid. No labels are trimmed
or normalized. These are later supplements, not the original pre-candidate freeze.

The initial native/source archives remain unchanged. Separate boundary evidence
retains the additional original queries, native outputs, first failure log and
corrected checks. Typed clock range and raw JSON override-order qualification are
not established by these private kernel comparisons.
