# Heating capacity does not meet its target

The symbolic relationship is `abs(h-1) <= eh AND SP-S >= et`. APAR modes 1 determine applicability; a G36 state number cannot be substituted.

The named OBA temporal policy updates occupied known-context EWMAs during warm-up, starts clocks concurrently and assesses an initial stable mode after 90 minutes. A continuously true result first confirms at 150 minutes with defaults. Rule 28 instead uses a complete known rolling hour and bypasses mode/persistence delay. These are explicit policy choices, not literal7365 Appendix 1 parity.

## Bindings and interpretation

Use the declared AHU hardware ID. Supplied context must identify oba-apar-context-v1 and oba-apar-table-v1 with exact classification tolerances. Commands remain required where the equation uses them. Normalize mixing against its explicit current controller minimum before averaging; minimum outdoor fraction is independent. No feedback fallback or inferred equipment alias is accepted.

## Worked arithmetic and limits

The fault and boundary vectors use independently frozen scalar arithmetic from the source-intake comparison oracles. Their reduced delays and unit-weight EWMA isolate the relationship; defaults and full temporal behavior have separate pre-native hand traces. Native code has not generated these expected outputs.

Read the source/crosswalk and full temporal hand oracles in [the intake](../../../docs/evidence/apar-intake/README.md). Known unsupported modes are inactive; occupied unknown context remains active/uncovered. Missing current operands cannot be rescued by a stale average. Discontinuities contribute no held duration.

## Numeric example

With the explicitly overridden example allowances (temperature 2 K, command 1/8,
fan correction 1 K where used), the fault scalar derivation is: valve deviation0<=0.125 and temperature error2>=2.
The rule fixture uses constant inputs, unit-weight EWMA and zero delays to isolate this
comparison. Those overrides are not the published 1.7 K/0.02/1.1 K defaults.

The processed scalar inputs in this example are `h=1`, `SP=22`, `S=20`.
All deliberate overrides are recorded in `vectors/fault/case.json`; where used,
the required target fraction is1/4 and the fraction allowance is1/8. Neither
example value replaces the published defaults. Raw command columns remain
percentages; h/c/d in this arithmetic are normalized operands.
