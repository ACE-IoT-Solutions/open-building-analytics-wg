# Content source policy

Reviewed 2026-12-13. Rule cards, lessons, figures and questions use original prose and artwork.
The source register is `spec/sources.json`; retrieval does not constitute content review.

## Basis labels

- `published-standard`: a published standard actually consulted at a named edition and locator.
- `public-addendum`: a public amendment, supporting only what that amendment establishes.
- `government-report`: NIST, DOE or other government research; an algorithm is not a code requirement.
- `open-source-code`: an implementation pinned by commit, not evidence of standard compliance.
- `engineering-practice`: a cited engineering convention, distinct from mandatory requirements.
- `oba-original`: our educational interpretation, invented dataset or proposed screening rule.

## Permitted use

ASHRAE publications remain copyrighted even when freely downloadable. Link to them; never vendor
PDFs, page images, tables, clause text or copied figures in rule or web assets. Use original short
explanations with precise locators. A necessary short quotation must be marked and reviewed.
Licensed source PDFs belong only in gitignored `sources-licensed/`. Source access and automated
retrieval do not imply permission to redistribute or to claim guideline review.

NIST reports may be used as algorithm witnesses with attribution; check third-party notices before
copying any component. PNNL reports are research evidence, not a blanket code licence. Re-express
algorithms and diagrams rather than copying report prose. LBNL data extracts require CC BY4.0
attribution, original file identity, conversion notes and reproduction instructions.

Open-FDD is MIT; preserve its notice when reusing data or code. VOLTTRON applications carry
per-file Apache-2.0/BSD notices; verify before reuse. Open-control-library is Apache-2.0; reference
its fault graphs instead of wholesale copying. Modelica/CDL libraries need their own pinned
licence and notice before reuse. GPL implementations may be results references only; no GPL code
is imported into the project.

## Evidence and review

Each numerical default, equation and applicability claim names a register source and locator.
Free documents have SHA256 pins. Dynamic landing-page hashes are retrieval records, not frozen
normative witnesses. A source marked unverified cannot support a published-standard claim.
`check_sources.py --online` verifies document bytes and URL availability; local checks verify ids
and any vendored files. Missing retrievals fail visibly rather than silently changing the pin.

Hand-derived examples show arithmetic. Our evaluator output alone is regression evidence and
cannot establish conformance. Cross-family variants retain distinct semantics. No claim of
commissioned controls or legal compliance is made by these educational screening rules.

G36-2024 has not been checked against the licensed full guideline. Public addenda can establish
selected claims from their own edition; that is not review of all intervening changes. Keep the
visible limitation on G36 cards until a named reviewer establishes the source chain.
