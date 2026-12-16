# Original 28 trace authority

Additive original PostgreSQL 17.12 observations close the historical summary-only
trace gap. All 28 inputs and earlier expected summaries remain unchanged.
The archive retains 262 rows as original text-protocol lexemes and type OIDs,
original SQL, unchanged scientific CTEs, observer projections and scope mappings.
All member hashes and projection prefixes were independently checked. No native
candidate or output was read before this source freeze. Native comparison is separate.

After source freeze commit7f4eaac, an offline comparison of the already frozen
first native outputs passed all28 traces/262 rows for Python and Rust. No native
process was rerun. Five complete trace fields match exactly, with source NUMERIC
text converted once to binary64 and signed bits checked without tolerance.
Together with the prior367 traces this establishes all395 success traces for
each frozen candidate. The separate first replay retains395 summaries and130
adapter refusals. No original input or expected file changed.

Raw source archive and member manifest are under `_generated`. The comparison,
reproduction program and decoded-byte verification are also retained there.
The task-owned PostgreSQL database has been dropped.
