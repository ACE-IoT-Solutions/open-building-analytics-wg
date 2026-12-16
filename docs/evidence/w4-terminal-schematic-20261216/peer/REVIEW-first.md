# Independent W4 terminal source review

Read all10 changed files at b23facc9 plus actual3 cards/figures, VPACC registry/
binding schema, theme/layout and RulePage. Source-only; no browser/numerical
replay or edits. All9 role anchors match declared required/figure role sets.
Controller/reference distinctions preserve occupancy/commissioning/thermal-path
constraints and avoid exact sensor-port claims. ARIA/useId/text alternatives,
unknown-role fallback, native keyboard scrolling and theme SCSS are appropriate.
The change is presentation-only; it does not evaluate faults or claim all6 W4
views. Dedicated dev fixture separation is correct.

HOLD, acknowledged by Root: actual highlighting is unreachable. RulePage246–262
only emits role/parameter/sourceOperand/aparOperand, while every VPACC symbol
has only vpaccOperand. The role table has no user selection path. Fixture/SSR
inject highlighted directly, so do not prove a real user interaction. Provide
accessible physical-role selection; do not invent one-sensor locations for
normalized/baseline operands. Root is implementing actual toggle buttons and
fresh browser assertions; this first pinned finding remains preserved.
