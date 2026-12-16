# Independent hand authority plumbing

`conformance/unitary_fcu.py` loads exactly 47 complete hand response envelopes
from the independently frozen 42-case and five numeric-case authorities. The
inventory has a fixed SHA-256 anchor and pins every literal request, expected
response, original authority receipt, member-pin ledger, source protocol and
diagnostic compatibility ledger. It computes no detector answers and performs
no legacy response projection. Raw requests retain their numeric lexemes.

The original 107 scientific comparisons, 76 transport controls, qualified fixture
variants and 13 strict legacy conflicts remain separate evidence. They are not
counted as 47 full-response passes or silently normalized by this loader.

The comparator preserves Boolean versus numeric kinds, nulls, array shapes,
complete object keys and binary64 bits, including signed zero. All authority
bytes are revalidated on every access. Missing or altered inputs fail closed.

Python and Rust runtime JSON resources explicitly enter their target provenance
fingerprints. Existing schedule authority context copying also copies these FCU
authority inputs, covering its installed-package and isolated-test callers. The
loader does not execute during ordinary unavailable-card evaluation. Native
admission and runner dispatch remain future steps; no current reports are changed.

Validation: 18 authority and target-specific fingerprint tests pass; the earlier
combined authority, schedule context and verified-card context selection passed
24 tests before adding four fingerprint cases. Scoped Ruff, repository type
checks and authored-source length checks pass. No scientific implementation or
Rust dependency changed, and no broad conformance rerun is claimed.
