# Six-screen API core checkpoint

This checkpoint adds explicit-binding Python, Rust, CLI, WASM and engine-worker routes for
`openfdd-ahu-screening-postgres-16b34032-v1`. All six real cards remain unavailable in every
language. The registration plan is prospective; there are no normal conformance reports or
installed public-wheel admission claims yet. The separate CSV playground interface is still
being implemented and is outside this checkpoint.

The exact APIs preserve all five frozen profile fields and the full approved UTC microsecond
domain. Standard plotting adapters evaluate native configuration, input and arithmetic first,
then refuse `unsupported_clock` at `/timeline/timestamps` when nonempty exact clocks cannot
round-trip uniquely to increasing absolute binary64 seconds. They never silently discard
points. Exact Python/Rust APIs and the one-rule CLI remain usable for that broader domain.

Python uses `run(..., screening_binding=binding)` or
`source_screening.evaluate_exact(..., screening_binding=binding)`. Rust uses
`screening_profile::evaluate_exact` or `evaluate_for_plot`. The CLI subcommand is
`screening --rule ID --input CSV --binding JSON [--params JSON]`. WASM has distinct
`run_screening` and configuration-only `preflight_screening` exports. The latter creates no
assessment and does not replace fresh configuration validation in actual evaluation.

Availability is checked before caller fields. New public configuration priority is parameters,
binding, then input/clock. The WASM decoder preserves this ordering for cyclic objects without
JavaScript parameter arithmetic, fake bindings or FDD evaluation. Root parameter and binding
decode errors use `/params` and `/screeningBinding`. Existing canonical and fifteen-rule Source
routes retain their numerical behavior and their separate profile discriminator.

The Rust parameter block was extracted unchanged into a shared internal helper solely to
support early transport validation. The original block/hash and hand controls precede its first
compilation. The previously peer-cleared candidate functions remain the arithmetic authority.

A physical positive catalog changes only six Rust capability entries in an owned minimal
build context, compiling the actual source/metadata guards. Python tests use a physical scoped
six-card positive catalog and restore/check the original card hashes. Neither technique adds
a production override or bypasses native availability.

Observed checks:

- 505 focused Python tests pass, including all frozen outputs, public exact/plotting routes,
  configuration priority, source/card coupling, escaped pointers and comparison negatives.
- Four actual positive Rust tests cover 179 successful five-field outputs, four batch arithmetic
  refusals, plotting and streaming boundaries; the real unavailable catalog also passes its guard tests.
- Actual positive WASM passes all 183 cases and 65 transport controls. Six exact CLI successes,
  four typed batch refusals and a broad-calendar exact CLI witness also pass.
- The final real 87-card WASM refuses all six known-unavailable IDs through both new exports
  before malformed/cyclic fields are touched (12 controls, zero callback touches).
- Ruff, focused Pyrefly, TypeScript, ESLint, domain boundaries and strict Clippy pass.
  The current 87 cards and all public vector fixtures validate.

The transport correction addendum preserves pre-code hand controls, before sources/hashes and
actual before failures. Six controls fail before and pass after: old APAR tokens are invalidated
before foreign-binding rejection, falsy Source6 parameter objects reach native validation,
reserved numeric equipment columns cannot hide identity data, and dynamic column pointers
are escaped. No candidate arithmetic or old Source15 entrypoint was altered for those fixes.

No performance acceptance, standalone package acceptance, full browser suite, normal 1928-row
report or live capability promotion is claimed here. Crate-local F7 packaging and the newer
prepared-APAR base will be merged after this source checkpoint; their independent freezes are
preserved. CSV editing/export/privacy and real registration require their own subsequent gate.
