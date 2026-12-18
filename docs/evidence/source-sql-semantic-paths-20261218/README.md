# Prospective SQL family path validation

The three family metadata validators accept the exact twelve handwritten SQL
paths from the authenticated source SQL proposal. Their existing Python, Rust,
R and unavailable capability checks remain in place. This prepares semantic
validation for admission; it does not apply the proposal or qualify execution.

The new metadata suite checks each complete before/proposed card with its own
existing family validator, then rejects a wrong SQL path and an unrelated CDL
capability for every card. It reads the existing literal fixture authority; it
runs no rule implementation, database query or oracle. Temporary fixture links
provide read-only authority context, not installed-artifact ownership evidence.

Verification: 48 new cases and the existing 31 exact-byte custody cases pass
(79 total). Ruff lint/format and Pyrefly with the explicit project Python 3.13
interpreter pass. The first test fixture used a card outside its declared root;
eight RESET/TRIM cases failed its existing relative-path check. The corrected
fixture retains the canonical relative layout. The first type-check invocation
selected the ambient Python 3.14 environment and could not find dependencies;
the explicit project interpreter resolves them with zero errors.

No canonical cards, schema, numerical logic, literal vectors, expected values,
report or dependency lock changed. Historical inverse composition, isolated
fixture closure, coordinated chilled-water schema custody and installed boundary
verification remain required before canonical admission. Previously built SQL
artifacts retain their original frozen source epoch.
