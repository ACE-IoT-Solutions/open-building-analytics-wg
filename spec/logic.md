# Typed logic trees

`logic.schema.json` is JSON Schema 2020-12. Expression leaves are `{role: name}`,
`{parameter: name}` or `{constant: number|boolean}`. Operators are `{op: name, args: [...]}`.
`kind: expression` contains `expression`. `kind: procedural` contains numbered `steps` and
`cdlReason`; diagrams and CDL generation must refuse procedural cards explicitly.

Numeric operators are add, sub, mul, div, abs, min, max and sqrt. Comparisons lt, lte, gt, gte
and eq return boolean. and, or and not require boolean arguments; isNull accepts any type.
Stateful numeric operators are countTransitions, startsPerWindow, rollingRange, rollingMean,
rollingStd, delta and rateOfChange. heldFor and cusum return boolean. Window/duration arguments
are seconds. The exact reset, endpoint and warmup rules are in `semantics.md`.

Arithmetic requires compatible quantity kinds, except multiplication/division may combine kinds;
comparisons require compatible dimensions. Temperature absolutes and differences have compatible
comparison dimensions but canonical role units remain explicit. Positions and commands use percent,
not fractions. A constant is dimensionless unless its use gives an unambiguous contextual unit.
The tools reject undeclared leaves, bad arity, nonboolean predicates, incompatible addition and
comparison dimensions. Null propagates; required-role missingness precedes logic evaluation.

`python scripts/logic_tools.py rules/g36.mzvav/fc01/card.yaml` reports generated LaTeX and graph
nodes/edges. The mathematical-string comparison is advisory: equivalent formatting does not have
to match byte for byte. Code in the language packages is independently hand-written; this tree
is a review and presentation artifact. CDL alone may generate an executable graph from it.

Example procedural rule (not an implemented catalog entry): a monthly energy-baseline comparison
first selects complete billing months, fits a declared weather-normalization model, then compares
residuals with a declared quantile. Encode these steps in `steps`; this is not representable by
pretending the monthly fit is an arithmetic leaf. It is not expressible in the current CDL subset.
