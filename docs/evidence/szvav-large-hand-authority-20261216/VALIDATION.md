# Source-only construction checks

Python3.13.14 expanded all36 recipe/length pairs. Segment counts and summed active,
covered and fault contributions matched the closed forms. All18 sample0/sample1
pairs had distinct requests, mode translations86400 and equal expected result
objects. Temporary expansions were not committed. These checks establish internal
consistency only, not independent semantic review or native conformance.

All18 translated2000-row requests and full expected envelopes validated against
local request/response schemas. Schema documents were loaded from local paths;
resolver working copies omitted absolute $id metadata to avoid remote lookup.
The first resolver setup attempted unresolved public schema URLs and failed DNS;
no remote content was obtained. The corrected local validation passed.

Ruff check and Ruff format passed for expand.py; pyrefly reported0 errors.
No detector/language conformance suite ran because this change only adds draft
hand authority and a standalone mechanical expansion helper. No native code was
read or executed. The generated checks.json summary is compact by design; it
records all36 consistency summaries without storing millions of repetitive rows.

Example expansion (fresh output directory, no native evaluation):

```sh
uv run python docs/evidence/szvav-large-hand-authority-20261216/expand.py \
  fc06-real-test-cuts --rows 100000 --sample 1 --output /tmp/sz-hand-sample
```

Expansion intentionally supports only the frozen recipe classes and two row counts;
it is not a general detector or an independent implementation of the full policy.
