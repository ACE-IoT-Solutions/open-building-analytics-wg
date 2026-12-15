# Qualified six-screen CSV and authored examples

The playground uses the dedicated `sourceScreening` profile discriminator and an explicit
qualified binding JSON field. It never infers equipment identity, proof provenance or role
aliases. CSV mappings perform source-unit conversion to canonical SI role columns; the native
binding independently determines which operands are admitted. An unmapped optional native
operand stays null even if a similarly named CSV column exists. Every declared optional
operand must have an explicit CSV mapping. Equipment labels retain their original text.

Native availability and parameter/binding preflight precede CSV clock conversion. The actual
native `run_screening` entry point receives the original UTC text and validates the complete
input before applying its plotting-domain refusal. No TypeScript fault predicates, source
summary arithmetic or reconstructed execution traces are added. The direct exact API and
exact CLI remain available for broader microsecond clocks that cannot be plotted faithfully.

The result view preserves nullable three- or four-member source summaries as exact decimal
strings. It explains retrospective forward holds, CASE false with missing inputs and the
absence of a five-percent floor. Full CSV exports retain original UTC text; a separate local
JSON export includes the explicit binding, supplied canonical SI parameters and source summary.
Mapping JSON also includes the binding text. Editing a configuration clears results and worker
export state. A failed assessment clears partial results. No dataset is persisted or transmitted.

Four actual production browser tests pass on the registered 87-card build, including native
binding/parameter/clock priority, exact labels `01` versus `1`, optional-null binding, full CSV
and binding JSON export, stale-export refusal, unsupported plotting clocks, six authored native
examples, and mobile 390-pixel light/dark accessibility. Serious/critical axe findings are zero.
All 50 Node tests pass. These functional runs occurred alongside backend checks and establish
no new performance acceptance.

Earlier tests used an explicitly owned temporary positive catalog before registration. Its
six generated Rust capability-only changes are recorded separately. An initial privacy-test
failure included the test worker/WASM preload before CSV ingress; moving the observation
boundary to after actual boot produced a passing no-network-after-ingress check. The product
made no after-ingress request. Two authored-example selector failures were test-only and were
corrected without changing product behavior. A working-directory setup attempt and duplicate
Playwright dependency resolution were also corrected before the actual current build run.
