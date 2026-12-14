# Dimensional typing review

This change repairs type analysis in `scripts/logic_tools.py`. It does not evaluate numeric
expressions, generate native predicates, or authorize an FC08 implementation. The
[machine receipt](logic-dimensional-typing.json) binds both maintained source files and
independent observations to base commit `0df5140a08ace686ca837252ad458741131c528a`.

## Algebra and compatibility

A private immutable dimension records canonical, sorted unit-atom exponents using exact
fractions. Multiplication adds exponents, division subtracts them and square roots halve
them. Consequently a sum of squared temperature allowances has squared-temperature
units, and its square root has temperature units. Temperature squared or its square root
cannot accidentally compare as a temperature. Commutative products and reciprocal
cancellation have consistent types. No numerical root-sum-square result is calculated here.

The existing temperature/error convention equates °C, degC and K for this analysis;
percent and dimensionless ratio are equivalent. These are semantic unit atoms, not a new
parser or conversion system for arbitrary SI strings. Bare literals retain contextual
compatibility in addition/comparisons. Expressions made solely from dimensionless literals by multiplication, division or
square roots have explicit dimensionless types. Boolean numeric operands remain invalid.
Windows retain signal dimensions or produce dimensionless counts; window durations and
heldFor retain their time/Boolean constraints. Rate of change divides by the time atom.

## Independent observations

The isolated patch passed39 tests. An independent agent then read its entire diff/tests,
reran those39 and checked seven additional type expressions: reciprocal cancellation,
square-root quotient, a window over a derivative, range/std/delta composition, compatible
and incompatible CUSUM dimensions, and rejection of a Boolean rolling mean. All passed.
These are type/presentation checks, not numerical fault-verdict oracles or human approval.

After shared integration, the independent agent reran the39 portable tests and all seven
additional expressions. Each complete analysis dictionary for the seven existing cards
matches its stored logic figure exactly, including LaTeX, graph, eligibility and errors.
No tracked native, card, spec or vector file differs from the base at this review boundary.
The implementation source hash is unchanged from the independently reviewed isolated copy;
the test hash changes because shared imports now resolve portably from the repository.

The parent's targeted run passes124 tests in89.23s across dimensional, staged and existing
schema checks. `make lint cards` passes with zero type errors; all six Node tests pass.
The machine receipt records the three observed log paths. No full native four-runner or
browser suite was rerun for this helper-only patch because native/card/existing-analysis
outputs are unchanged. No new full pytest suite or publication result is inferred. Existing FC06 acceptance and its remote status retain their own receipts.
