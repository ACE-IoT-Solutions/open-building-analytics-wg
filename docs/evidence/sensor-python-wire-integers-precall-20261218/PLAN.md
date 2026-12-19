# Owned integer transport: source audit before probes

The declared integer lexical domain remains unbounded. No4300 admission cap,
process-wide `set_int_max_str_digits` call or hidden environment switch is allowed.
Current metadata-only CPython3.13.14 process reports4300 before/after importing
frozen native modules; default4300/threshold640/bits30/size4, actual flags and clean
environment are retained. This is **current metadata**, not a retroactive claim
that the125 historical detector invocations captured this setting. Those bounded
124 unique fixtures do not qualify huge integers.

Source sites are pinned in _generated/source-sites.json. IntegerLexeme.__new__,
integer scalar tags and datetime tick strings call host decimal parsing. Index
scalar/name text, caller metadata str/repr, fingerprint json.dumps and eventual
result JSON export can call host integer formatting. Native measurement coercion
(pd.to_numeric/float conversion), finite parameter admission and timestamp
operations are a separate scientific layer; outcomes there beyond124 are unknown.

Proposed owned primitives are:

1. Decimal parse in at-most9-digit ASCII chunks, accumulating exact Python integer
   `value = value * 1_000_000_000 + chunk`; consume sign separately. Python int of
   each short chunk is below the process threshold. No binary64 projection.
2. Decimal format by exact divmod1e9, emitting the first short limb and nine-digit
   padded remaining limbs. All host str/format inputs have at most9 digits.
   Preserve token spelling separately: integer -0 normalizes to integer0 while
   float -0.0 retains its binary64 sign.
3. An owned JSON renderer for strings/bools/null/lists/str-key objects/integers and
   floats. Strings and floats reuse standard JSON escaping/float representation;
   integers use owned formatting. Sorted-key/default-space/ensure_ascii layout
   must match the existing fingerprint byte policy. Public object returns need
   an explicit owned lexical export path; caller json.dumps is not a guarantee.
4. Index integer labels use owned decimal text. Datetime ticks still have their
   explicit signed64 storage bound; consuming an excessive magnitude may refuse
   that clock domain after lexical ownership, not leak a4300 transport cap.

No primitive implementation/probe has run. Before any implementation is connected
to scientific paths, freeze source/controls and run transport-only tests with the
unchanged host setting, then review. Fingerprint behavior for huge unknown tuners,
metadata identity coercions and pandas measurements/indices needs explicit source
controls/authority or a separately reviewed extension. Do not manufacture a
healthy/error result or silently change the existing124 expectations.

The independent worksheet uses literal powers-of-ten-plus7 digit strings and
manually declared sorted ASCII JSON. SHA1 values are mechanical hashes of those
bytes, not detector-derived expectations. Its11 controls include4300/4301/5001
positive/negative integers, index/fingerprint layout, -0/-0.0 and a malformed
leading-zero tag. No arbitrary-integer parse/format operation generated them.
Rust's original5bdf packet had a40-character full hash mislabeled First12; it is
preserved. Corrected1 has full and12-character prefix fields, with unchanged
number/layout bytes. This source-only finding is not a scientific mismatch.

Unexecuted primitive source is now available as `primitives_proposed.py`, outside
all native package imports. It provides chunk parse/format and a string-keyed,
default-layout JSON renderer. This source has only been parsed/formatted/linted;
none of its functions has been called, and no original detector, native kernel,
lexical loader or fingerprint path has been rewired. Root review precedes the
first transport-only control calls. For the six long decimal cases, independent
arithmetic `10**(digits-1)+7` (with sign) can check the parsed integer without
host large-decimal parsing; manual literal bytes separately check formatting.
