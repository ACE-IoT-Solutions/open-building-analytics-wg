# M1 attribution and source-pin audit

Codex agent `/root/sources`, 2026-12-13. This is a repository/source-distribution audit, not legal
advice or publication authorization. The owner confirmed MIT original code and CC BY 4.0 original
prose/figures, and chose an original stylesheet instead of copying unlicensed ACE source.

| Material actually used | Evidence and retained terms |
| --- | --- |
| Open-FDD roles/schema and generated registry/math draft metadata | Exact commit lock; MIT licence bytes match pinned upstream; notices identify copied raw drafts separately from authored teaching prose. |
| Brick/QUDT/Haystack term witnesses | Full-source and selected-subset hashes, selection descriptions and complete BSD/CC BY/AFL declarations. QUDT upstream declaration is retained separately from full CC legal text. |
| Modelica Buildings 13.0.1 public audit | Seven remote file hashes verified. Exact License.mo retained with DOE/copyright/disclaimer/improvements grant and NetBSD notice; no claim of a generic unmodified BSD licence. No executable source was copied into packages. |
| ACE visual material | No copied stylesheet/assets are distributed. Provenance manifest explicitly records original-style policy and inspected revision with no assumed licence grant. |
| Original diagrams and lessons | Handwritten Vue/SVG and original explanations; no ASHRAE table, figure, PDF or clause text is reproduced. Public source links/basis labels remain distinct from guideline compliance. |
| Browser runtime/presentation | Vue/KaTeX/Shiki MIT declarations retained. Exact npm Vue notice differs from upstream tag wording; both are preserved without asserting byte identity. |
| KaTeX fonts | Actual installed TTF name-table declarations establish SIL OFL 1.1, copyright and reserved font names. Full OFL plus family-specific declarations are retained; fonts are unmodified. |
| Locked Rust dependencies | Conservative complete resolved graph notices copied from crate sources and indexed against Cargo.lock versions/archive checksums. Includes build-only and other-target crates without claiming all link into each binary. ts-rs workspace MIT retained because crate archives omit it. |

`check_sources.py --online` now checks document bytes, all referenced LBNL audit files, full
ontology source hashes, retained licence bytes and available immutable licence witnesses; local
checks also verify retained Cargo notices against their recorded hashes/locked package identity.
`sync_dependency_notices.py --check` compares retained Rust texts to installed locked source and
checks the browser notice bundle. `--web-only` assembles retained notices without Cargo.
Browser distribution includes a `licenses/` directory, so the source notices are also accessible
alongside shipped CSS/font/WASM assets. Future package archives still require their release-specific
notice inclusion gate; this audit does not claim those archives have been published or inspected.

## Review and conformance labels

All three M1 cards are `reviewed` with a dated **agent** source/content review record. No human
reviewer or full licensed-guideline review is invented. Their declared implementations are
`implemented`; language verification comes only from current corpus-bound reports.

The validator's previous verified-card weakness was fixed: a card claiming `verified` must have at
least two fresh, complete, passing native language cells for that rule. Four independent guard
fixtures verify missing second language, stale second language, failed second language, and a valid
two-language report set. The current cards remain reviewed during final report regeneration.

The typed logic checker accepts all three current predicates and their declared units/operators.
Handwritten LaTeX uses different teaching symbols from the generated expression rendering;
string comparison is explicitly advisory, not represented as proof of mathematical equivalence.
The independent equation/default/timer/coverage review is recorded in m1-rule-page-audit.md.
