# Native CDL integration

This admission adds native Rust generation/execution for the sixteen existing
0.2 cards: FC1–FC15 and sensor flatline. It does not complete the wider workplans.
The original 3,015 golden files remain byte exact.
The later combined W5 integration passes111 production browser checks plus
mounted acceptance,28Node checks and seven fresh1,005-case reports; its
raw receipt is in `combined-w5/receipt.json`. This run uses per-file clipboard
permissions with no Root global grant. Original timing budgets remain unchanged. Parsed card changes are
restricted to revision and CDL implementation metadata; expressibility decisions
and other native predicates are unchanged.

The layered source manifests are retained under `layers/`. The original three
hand-built semantic/execution pairs and their default profile are preserved
under `packages/cdl/rules/handbuilt`. Root independently validated all six with
the pinned published `cdl 0.2.0` executable; this is also a normal Makefile gate.
The generator and executor use the locked registry crates, not sibling binaries.

Root checks before the separate Modelica compatibility correction:

- Full `make lint cards test`: 3,777 Python passes, one historical skip,
  51 canonical Rust tests and all 77 mutation controls killed.
- Complete `make cdl`: 67 Python checks, standalone Rust tests, five literal
  hand cases, all 1,005 canonical cases, complete independent Python trace
  agreement and published CLI validation of 2,010 per-case and 32 default graphs.
- A fresh sdist-built wheel passes all1,005 cases through each of two CSV
  loaders, exact metadata/card bytes and typed/ASCII ingress controls.
- Seven fresh native reports, each 1,005 passes, produce 96 verified cells.
  Both actual R runtimes pass 1,005 and `R CMD check` with `Status: OK` after
  card metadata refresh; the separate R receipts retain their exact logs.
- Frontend build/types/lint/format, 28 Node checks and all 99 production browser
  checks pass. The browser run takes 1.5 minutes; mounted machine assets pass
  separately. The original worker cohort gives median/p95 0.10/0.30 ms;
  chart p95 is 2.10/2.20 ms. Raw cohorts and the unchanged 100,000-row capacity
  records are retained in `root-browser/`, outside Playwright cleanup.

CDL source assets use authenticated deferred loading: selecting the CDL tab
fetches the full graph, renders at most 200 highlighted lines and copies the
complete source byte exactly. All sixteen graph bodies are checked against the
canonical files. Component replacement, corrupt/missing assets, descriptor
identity, cache reuse, keyboard and accessibility are covered. No graph source
is fetched by default or by the playground.

Finite ingress, bounded clock projection and explicit unsupported-profile
refusals are part of the package contract. FC1 supports variable observation
clocks; ring-based profiles require integral milliseconds and bounded slots.
These checks establish the documented batch profile, not arbitrary streaming
or every finite parameter configuration. Source-set symmetry, actual Cargo
binary custody, complete unique result identities and before/after hashes
precede evidence writes. These are local artifact-integrity checks, not
hostile-toolchain attestation.

Sixteen Modelica files are emitted. The earlier independently executed external
checks translated all sixteen and retained structure/values/units/bounds, but
bare modelica-json lost final constraints in every file. A separately reviewed
compatibility correction and CI roundtrip are still pending here; no numerical
Modelica parity is claimed. The sibling editor also omits its component CSS:
its glyph sizing defect remains an explicit CDL2 visual gap, documented in
`../cdl4-modelica/editor-gap.md`. Diagnostic stylesheet injection did not close it.

Maintainer outreach remains owner-held. First Linux native CI passed, including18Rust/67Python tests,1,005cases,
full Python traces, all2,048 CLI validations and actual Rust1.85 tests. Its
web run passed97/99 and caught a clipboard-test permission setup gap masked
by the Root local config. Explicit per-file permissions then pass all7focused
checks with no assertions changed; the final exact-head CI remains required.
Merge and actual public CDL
acceptance are separate gates; this receipt does not claim them.
