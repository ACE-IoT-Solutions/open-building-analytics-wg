# JSONPointer production ingress correction

The original 522635 production layer is preserved byte-for-byte in the external
snapshot recorded in `receipt.json`; its original manifest remains unchanged.
This overlay fixes only dynamic error-path formatting. Unknown or missing object
keys and unknown parameter names now escape `~` and `/` as JSONPointer segments.
Known registry paths, numerical predicates, clocks and successful results do not
change. Six static controls were authored and failed before the correction.

All 688 affected candidate, metadata and static API controls pass. The 351 full
captured outputs remain byte-identical to the original independent candidate.
Actual normal conformance passes 1,769 cases. The new wheel is built from its sdist
and installed noneditably outside the checkout; both loaders pass all 1,769 cases
with bit-exact full-output/timeline parity and exact 59-card bytes/descriptions.
The two distribution license entries and separate Source notice are preserved.
The previous full Python suite remains separately scoped to the previous layer;
this error-only overlay does not claim a repeated full suite or browser/performance
acceptance. Root owns final integrated global gates and canonical reports.
