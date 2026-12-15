# Economizer mathematical presentation overlay

This original presentation overlay replaces the six placeholder equations with the
reviewed source-native row predicates and 43 typed symbols. Each equation explicitly
applies after the native SQL gates. It is descriptive mathematics, with no numerical
AST, operator implementation, timing substitution or capability promotion.

Direct inputs and tuners use declared role/parameter references. A closed
`economizerOperand` label set represents only the local row predicate, selected passive
weather, signed ratio, row threshold and zero-coalesced heating command. Schema checks
confine these read-only labels to economizerScreening and reject their use in all 104
prior cards. Six separate presentation files fix the authored math metadata; the runtime
registry remains byte-identical aa880c43bdd59515f17a74f26b1c701932d058fd52cc9eb38392e51088d738ae.
No role, parameter, procedure step, binding, input, expected result or capability changes.

ECON-4 shows the signed subtraction/division/multiplication order, source NULLIF and
row-dependent minimum threshold: NULL for bound zero; unreduced source fallback 21 for
missing/out-of-range minimum; otherwise max(positive minimum minus margin 5,0). Notes
explain that a NULL comparison threshold does not suppress selected overflowing source
arithmetic. ECON-5 keeps both strict outdoor-versus-target branches, the equal-target
hole, missing-command COALESCE and mandatory same-preheat-coil qualification. Other
comparisons retain their source strict/inclusive limits, exact percent units and passive
weather selection/context. No source formula is replaced with canonical screening logic.

Notes use the existing renderer's supported single-dollar inline syntax. The global
renderer is unchanged. Symbol meanings use words rather than bare vertical-bar table
separators. Equation and symbol HTML are enriched from the card math, with matching
nonempty TeX annotations and rendered KaTeX spans on all six pages.

The source head is 0e555b9cf8cd27ef103dafa3bbc421502baa303d. Exact six card/notes preimages
and metadata/schema preimages are under _generated/preimages/. field-diffs/ records each
complete before/after math object and only the changed notes section. All other card
fields and all notes outside that section are checked equal. The prior registry, original
104 cards / 8541 vector files, 355 reviewed expectations and all 1557 adopted vector files
and 1557 public copies are unchanged. Source kernels and conformance reports are untouched.

Focused checks pass: 103 metadata/schema/custody/compatibility tests, 110 card/fixture
validation, 65 web tests including 7 actual-rendered-math checks, TypeScript, generated
types, ESLint, Ruff, pyrefly and authored-file length. _generated/ retains exact baseline
rendering-defect reproduction, an initial over-broad raw-TeX test failure and final logs.
The test now distinguishes intentional MathML TeX annotations from visible raw TeX while
still requiring complete nonempty exact annotations and three cells per symbol-table row.
No numerical producer or browser session was run. Independent presentation/source review
and actual browser checks remain separate admission steps.
