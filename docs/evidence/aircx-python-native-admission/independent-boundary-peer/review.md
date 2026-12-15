# Independent Python typed-boundary overlay receipt

Reviewed only the enum string guards and integral schedule-minute normalization in
_binding.py at86e67d288e34e42cb5b2656170b066203ac73578. Runtime source changes are
confined to those two boundaries. Original candidate/overlay trees were not edited;
no live adoption or capability promotion occurred.

Both historical evidence freezes and their archived evidence pins were verified:
ingress28 source/evidence files plus7 archive members, and schedule32 files plus9
archive members. The final wheel SHA is
5976e08181c6a0b510a1a5cad7b9987d8b02c5b60d230b6fd88b1212807dd033. All16 wheel
runtime/data bytes match the final freeze; all16 independently installed runtime
files also match. The review used a fresh external CPython3.13.14 environment with
python-I and package imports from site-packages. Installed tzdata2025.2 reports
IANA2025b. No host timezone source or repository import path was used.

All102 independently authored boundary controls pass. Enum probes cover list,
object, nested containers, null, Boolean and numeric selectors, with an invalid
frame to verify static refusal priority. Unknown string enums retain typed
unsupported_topology refusal when their remaining binding is otherwise valid.
Schedule probes cover weekly intervals and date exceptions at both endpoint
fields: integral float/int complete-output equality, zero/negative-zero empty
intervals, adjacent intervals and inclusive upper minute bounds. Boolean,
fractional, NaN/infinity, text/container/null, huge integers and out-of-bound values
are refused at the expected endpoint pointers. Duplicate empty, overlapping,
reverse and nonzero-empty intervals remain refused after normalization. Caller
configuration stays unchanged during normalization.

An independent installed-wheel replay also passes454/454 released cases with no
exceptions. The unchanged strict comparator checks all ten fields, member types,
nulls, array order/length, numeric binary64 bits, wireHex and microsecond strings.
The original corpus manifest and all908 file pins were verified before replay.
The raw installed JSONL remains at
/tmp/oba-aircx-python-overlay-independent-review-20261215/installed-replay-actuals.jsonl;
its SHA is recorded in receipt.json. This independent loop's JSON formatting is not
the author's capture serialization; equality is assessed structurally and by bits.

No confirmed issue was found in these two narrow changes. This receipt covers
the tested boundary matrix and released454 valid histories; it does not claim
exhaustive malformed combinations or unrelated ingress semantics. The complete
102-control results, source/wheel/freeze pins and execution isolation are retained
in receipt.json; verify.py is the independent driver.
