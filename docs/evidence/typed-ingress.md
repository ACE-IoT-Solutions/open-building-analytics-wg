# Typed classifier ingress and explicit CSV numbers

Numeric text supplied directly to the typed Python and SQL classifier APIs was silently
coerced into state and timestamp evidence. The [pre-fix witness](typed-ingress-before-fix/proposal.json)
pins the original source and two hand-authored inputs/expectations written before either
observed evaluation. A supplied state string now produces missing evidence; a timestamp
string produces the declared invalid-timestamp envelope. Native Rust uses numeric vectors,
so this receipt makes no Rust string-execution claim.

The typed scalar guard now accepts finite real numbers and rejects strings and booleans.
Python NumPy integer/float arrays remain supported. SQL also rejects malformed column or
vector containers with a stable structural-error envelope. Three additional hand-authored
container cases supplement the original two API-boundary cases. Their expected JSON is
literal; no native implementation generated it.

CSV numbers are explicitly parsed at adapter ingress. This separation matters for columns
containing both valid numeric lexemes and invalid text: valid neighbors must retain their
numeric values, while invalid cells become missing evidence. Python keeps pandas' pinned
round-trip floating parser for numeric columns and normalizes mixed/text role columns per
cell. SQL classifier, independent-rule and stage CSV adapters share an explicit lexical
number parser. Timestamp text remains owned by the existing UTC adapter.

The original44 classifier CSV cases,25 stage cases and1005 fault cases retain their bytes.
The five typed API cases are separate and do not inflate those corpus counts. All source
and golden checks are revision-scoped; [the receipt](typed-ingress.json) records the local
checks. Native conformance reports must be refreshed after admission into the current
branch. This is a typed-ingress correction, with no new rule or generic logic interpreter.

The [independent review](typed-ingress-peer-review.md) is clear: 90 focused
Python classifier/stage checks were rerun and all 3,222 original fixture files
match HEAD. The complete local suites pass 1,231 Python tests (one preserved
legacy skip) and 2,172 SQL tests on DuckDB/PostgreSQL. Types, lint, formatting
and reference checks pass. Current admission is based on merged R package ec01d4c: the full repository
gate passes 3,586 tests plus one preserved skip, 51 Rust tests and 77 killed
mutants. All five reports are fresh with 1,005 cases each and 64 verified
cells. A [fresh installed wheel](typed-ingress-installed-wheel.json) passes
both full CSV loaders, all five typed API fixtures and the mixed CSV boundary.
No frontend or WASM source changes; the final CI web gate covers refreshed
matrix metadata. No additional local full browser run is claimed.
