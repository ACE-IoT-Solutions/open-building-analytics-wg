# FCU production integration, behind unavailable cards

This integration preserves the pinned source protocols, independent hand authorities,
and Python and Rust adoptions. The five FCU cards remain unavailable. The receipt
compares source bytes with the reviewed adoption and authority commits and confirms
that existing rules, frontend, conformance reports and Rust dependency files are unchanged.

The 30 Python boundary and stage tests and scoped Ruff checks pass. The repository
length check fails on the byte-preserved generated Python definitions resource
(1305 lines). A lossless resource-layout followup is needed before admission. Rust
was not rebuilt during this integration; prior adoption evidence remains scoped
to its original execution. No fresh cross-language conformance is claimed.

These rules provide educational reference screening logic, not commissioned controls.

A subsequent lossless relocation places the frozen definitions resource under
`unitary_fcu/_generated/`. The original custody receipt above remains historical.
The relocation receipt proves identical bytes and an admission AST differing only
by that resource path. The rebuilt wheel contains the exact resource at its new path.
The repository length check and 30 owned tests now pass.
