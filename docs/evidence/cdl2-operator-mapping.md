# Typed logic to standard CDL blocks

This is the CDL2 mapping for the fifteen current G36 AHU cards and flatline, separate from the preserved hand-built CDL1 programs. Other rule profiles fail explicitly before any pipeline is guessed. The compiler
reads a card's typed S4 expression and explicit pipeline. It constructs `cdl-model` composites,
exports semantic CXF, elaborates closed root parameter references, round-trips CXF and executes
with the published pinned 0.2.0 crates. Host code transports raw values, finite flags, held
values, clocks and source-authorized event boundaries; it never computes a verdict, mean,
transition count, confirmation streak or duration summary.

| S4 construct | Elementary CDL implementation |
| --- | --- |
| Current role | Real connector plus Boolean finite-valid connector |
| Processed role | Independently declared measurement-bank signal and window-valid signal |
| Parameter | Standard Constant with closed `rule.<name>` reference; root declaration has card default, bounds and SI unit |
| Numeric/Boolean constant | Real/Logical Constant |
| add, sub, mul, div | Add, Subtract, Multiply, Divide; domain guards and input Switches prevent eager nonfinite evaluation |
| abs, sqrt | Abs, Sqrt; negative square-root input is replaced before evaluation and invalidates its result |
| min, max | Min, Max |
| gt, lt, gte, lte, eq | Greater/Less and Boolean composition; strict/inclusive boundary preserved |
| and, or, not | Logical And, Or, Not, with separate evidence validity |
| isNull | Logical Not of operand validity; output itself is valid |
| countTransitions | FC4's explicit operating-state/window profile: delay chain, difference, threshold and trailing sum |
| rollingRange | Flatline's explicit sensor/window profile: past delay chain, Min, Max and Subtract |
| rollingMean, rollingStd | Explicit unsupported AST temporal profiles; current card means are pipeline windows |
| delta, rateOfChange | Explicit unsupported AST temporal profiles pending a declared sampling contract |
| cusum, startsPerWindow, heldFor | Explicit unsupported compiler operators pending block-state profiles; no mathematical impossibility claim |

Variadic arithmetic lowers left to right. A compile-time dimension checker preserves temperature,
pressure, time, flow and dimensionless products, quotients and square roots. Direct numeric
literals can acquire add/compare context; multiplication/division literals are dimensionless.
Boolean arithmetic, undeclared references and processed roles without a declared window fail
closed. Units `%` and `1` share the dimensionless type; temperature allowances in K and measured
Celsius share the temperature dimension, as in the canonical teaching checker.

## Pipeline blocks

Independent banks use standard MovingAverage over held values, with a separate per-role
validity Timer. The observation is assessed before its next held interval begins: a missing
current sensor can retain a known past mean diagnostic while making the current assessment
unknown. A zero window uses the current connector exactly. Other missing operands and
unsupported/unknown operating states preserve valid measurement banks.

A large finite mean uses bounded standard delay slots, a common maximum absolute value,
source-segment grouped weights and normalized accumulation. The ordinary integral path remains
unchanged while its absolute integral is safe. Operand switching happens before arithmetic:
a downstream Switch cannot conceal a nonfinite intermediate from the eager executor. The
normalized sum is clamped only to its convex bounds. The source segments include original rows
and authorized mode/test boundaries, rather than merging equal values across distinct evidence
segments. The decimal JSON bridge enables serde_json's `float_roundtrip` feature. RSS allowances in the current cards are independently bounded to at most 20 K; their squares cannot overflow. The compiler does not promise a generally reassociated hypot transformation for arbitrary out-of-scope ASTs.

Fan proof and max-gap resets, startup activation, state applicability, input eligibility,
mode suppression, bounded commissioning, confirmation and summary integration are graph
signals. A false or unknown eligibility clears confirmation without bypassing the state/window
banks. The test override bypasses only mode and confirmation delays. Ordinary startup and
confirmation deadlines do not synthesize observations. The summary graph separately integrates
known unsupported running time and unknown fan-proof time, preserving the canonical precedence.

## Explicit execution profiles

Ordinary independent means accept irregular f64 observation intervals supported by the published
time API. Oversized gaps are excluded; no synthetic clock rows bridge them. Large finite means
require a strict representable millisecond lattice and 1–256 storage slots per affected window.
FC4 and flatline retain their prior strict millisecond/1–4096 slot profile. The existing total
clock projection ceiling is one million rows, checked before allocation. Refusal is an
`unsupported_profile` result and a failing required conformance case, never a healthy verdict.

All CLI overrides rebuild graph structure and event projection from the same validated mapping.
Direct semantic-CXF root editing remains deliberately restricted to the existing pressureError
scalar demonstration; other edits fail with `profile_requires_rebuild`. No unused parameter
metadata is presented as functional configuration.

The editor export uses the published `cdl convert --to json` and supplies a project-v1 layout
with separate, nonoverlapping 260-by-140 pixel cells. Embedded open-namespace position hints are
nonsemantic. Editor projects contain elaborated execution graphs, so they do not pretend the
published editor implements OBA's closed parameter elaboration. Browser visual acceptance is
separate from structural conversion and is not implied by this export.
