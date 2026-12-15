# Freeze ledger

Freeze: original-hand-draft-v1, 2026-12-15. This directory is deliberately outside
the main checkout. Only documentation and source-pin metadata were authored/copied.
The source-pin metadata was copied verbatim from the independent source review.
No upstream module import, SQL execution, evaluator, candidate, numeric implementation,
serializer/materializer or output generator ran in producing these records.

Review targets: contract.md (proposed API/admission and source variants),
hand-records.md (literal histories, handwritten row expectations and rational source
summaries), source-pins.json (exact intake identity). freeze.sha256 authenticates
these three immutable original draft files. This ledger is separate provenance.

Known pending work: independent arithmetic/semantic review; PG17.12 NUMERIC text
format proof; independent percent operation-order discriminator. Each is a separate
gate. Exact rational records do not depend on guessing decimal output scale.
Do not materialize fixtures before independent hand review. Do not evaluate native
candidates or execute the upstream source until the root task's next authorized gate.
