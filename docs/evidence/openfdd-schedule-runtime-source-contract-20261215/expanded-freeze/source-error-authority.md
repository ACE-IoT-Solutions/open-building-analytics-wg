# Error authority before actual PG17.12 execution

The only governing screen is the original pinned PostgreSQL SELECT. No database was used
for this freeze. The following original MIT source is authority for caught occupancy
parse failures, not authority for invented database error strings:

> WHEN invalid_text_representation OR numeric_value_out_of_range THEN RETURN NULL;

Locator: inherited upstream/sql/fdd/postgres/postgres_helpers.sql lines9–10, hash in the
unchanged source-manifest.json. Thus occupancy `not-a-number` and `1e99999` are non-null
strings whose try_double result is NULL; neither satisfies numeric-unoccupied. Unknown
labels remain assessed occupied in MOTOR. Numeric proof `1e309` is a proposed finite-float8
adapter refusal before a SELECT; it is not the occupancy helper's caught error path.

Pinned [platform source](platform-witnesses/manifest.json) identifies PostgreSQL REL_17_12
commit `702b3dc86d35bcc08c8e23cffa3c4d9fe9d32c85`, exact original full-file hashes and exact
line slices. The original [COPYRIGHT](platform-witnesses/COPYRIGHT) accompanies the material.
float.c lines380–507 accepts NaN and signed Infinity, diagnoses numeric out-of-range and
rejects trailing garbage; float.h lines254–330 defines the comparison behavior. Its comment:

> We consider all NaNs to be equal and larger than any non-NaN.

Accordingly `NaN <= .05` is false, positive Infinity fails the unoccupied comparison,
and negative Infinity satisfies it. Those are fixed string-occupancy source judgments,
not admitted nonfinite numeric cells. numeric.c lines4648–4674 shows numeric-to-float8
through numeric_out and float8in; float.c lines903–910 delegates internal comparison to
the NaN-aware float8_gt/lt helpers. No Rust/Python reimplementation supplied this authority.

The float8 parser also names its static failure branch (float.c lines480–485):

> errcode(ERRCODE_NUMERIC_VALUE_OUT_OF_RANGE)

That source enum is authority for the parser branch, not a recorded exception from our
transport or SELECT. Raw-transport probes keep actual SQLSTATE/text pending.

No currently admitted finite numeric fixture is asserted to force a PostgreSQL arithmetic
exception. Actual PostgreSQL exception class, SQLSTATE, message, numeric overflow behavior,
missing-history-column handling and transport cast failure require the owned PG17.12 source
comparison. They remain pending and must never be replaced with synthetic healthy summary
or candidate-produced error text. `pending-source-probes.json` freezes deliberate source
execution probes separately from closed adapter requests. These probes do not authorize
unsafe writes, import a renderer, or promise a specific unobserved exception message.
