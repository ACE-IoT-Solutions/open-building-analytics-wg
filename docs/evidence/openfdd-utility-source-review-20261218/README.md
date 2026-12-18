# Utility aggregate source review and hand worksheet

This advances the two SQL-only utility entries in C3 from the
[remaining-source intake](../openfdd-remaining-source-intake-20261215/README.md).
It is source review and unreviewed hand arithmetic. No Source renderer, query,
candidate, database, card registration or conformance campaign ran.

The original PostgreSQL SELECTs at commit 16b34032 return aggregate proxy rows.
UTIL-INTERVAL computes whole-query MAE over an exact timestamp inner join;
it does not calculate a rolling MAE or elapsed fault time. Its 720 output is
fixed even for one matched timestamp. No matching BAS rows can produce 0 through
a NULL comparison, so 0 is not evidence of physical health or complete coverage.

UTIL-MONTHLY groups BAS energy by UTC YYYY-MM and joins from utility bills.
Every bad utility record contributes 720, including duplicate bill records and
February. No joined rows produces NULL fault_hours, whereas a nonpositive bill
selects 0 before division. Neither utility output supplies measured coverage
or a meaningful fault percentage; covered_hours and fault_pct remain NULL.

BAS rows with both energy and power NULL are removed BEFORE LEAD. Provided
energy wins COALESCE. Fallback power uses the next retained row and includes
a gap of exactly 3600seconds; a larger gap contributes 0 energy, which can still
produce a utility mismatch proxy. No trailing hold, equipment fan gate, bill
deduplication or cross-tenant inference may be invented.

The [literal worksheet](_generated/hand-worksheet.json) has 24 hand examples:
threshold equality, empty/missing observations, gap equality/overage, original
eligibility branches, irregular clocks, duplicate joins, UTC month keys and
selected-arithmetic laziness. Inputs are explicitly SOURCE-WIRE kWh/kW. They
are not SI rule cards or claimed complete seven-kind canonical vectors.
Binary64-sensitive percentage equality includes a rounding explanation. The
interval CASE returns NUMERIC (OID1700), so its expected proxies remain decimal
text with scale1; the monthly explicit float8 expression returns OID701. These
are static type expectations awaiting query observation. PostgreSQL17 documents
[numeric constants](https://www.postgresql.org/docs/17/sql-syntax-lexical.html#SQL-SYNTAX-CONSTANTS-NUMERIC)
and [CASE type resolution](https://www.postgresql.org/docs/17/typeconv-union-case.html).
The initial unexecuted logical-number sheet is preserved separately; no observed
query result or candidate output was used to repair its type carriers.

Before implementation: obtain independent arithmetic/physical review; define
passive BAS-to-utility scope and unit provenance; preserve duplicate relation
multiplicity and resolve power-only tied-clock nondeterminism; choose an SI
adapter without narrowing representable Source inputs; freeze renderer/retired
control priority and runtime dependencies; compare the unchanged Source SELECTs
against the hand rows. The finite SI/Source conversion domain and very large
Source-wire power example remain explicit design questions. Original notebook
prose describing 720 as fault time must not become an authored claim of measured duration.

A reviewed aggregate schema should preserve these proxy/NULL meanings at Level 1.
It must not fabricate per-row flags or convert the 720 proxy into canonical
measured faultSeconds. No aggregate-to-timeline policy is adopted here.

[Source pins](_generated/source-pins.json) cover the two original SELECTs,
renderer, tuning, defaults, input contract, adaptation README and MIT license. Full original source members
are preserved under _generated/upstream; large source documents retain their
exact bytes, while this authored review stays below 500 lines.
