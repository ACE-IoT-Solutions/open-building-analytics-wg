# APAR displayed-order boundary addendum

This separately pinned note supplements complete checkpoint77826 without changing
its files, cases or policy. These are operand-level binary64 witnesses, not an
APAR kernel run or a new temporal expected array. The governing source expression
is `abs(h-1)<=epsilon_h` (likewise cooling), as transcribed from NISTIR6964
Table3.1, printed25/PDF30. The source specifies the inequality; binary64 evaluation
order and absence of an extra tolerance are the named OBA policy.

Preserve the displayed subtraction, absolute value and inclusive comparison. Do
not substitute `h>=1-epsilon_h`, round an operand to a decimal percentage, or add an
undocumented epsilon. Algebraic equivalence over real numbers does not establish
binary64 equivalence. A current command of98 percent normalized by100 rounds to
the binary64 value denoted by decimal0.98. A seeded bank can contain that value;
these witnesses supply already-resolved operands and make no claim that every
later EWMA recurrence leaves that bank bit-identical.

## Independent exact-integer derivation

Binary64 decimal0.98 is `0x1.f5c28f5c28f5cp-1`, exactly
`2206763817411543/2251799813685248`. Decimal0.02 is
`0x1.47ae147ae147bp-6`, exactly `5764607523034235/288230376151711744`.
The subtraction from1 is exact here: close operands satisfy Sterbenz's lemma.
Consequently `abs(0.98-1)` is exactly
`45035996273705/2251799813685248`, or
`5764607523034240/288230376151711744`. It exceeds the stored default allowance by
exactly `5/288230376151711744`. The displayed inclusive comparison is **false**.
The alternative subtraction `1-0.02` rounds back to stored0.98, so the rewritten
comparison is true. That contrasting result is precisely why the rewrite is
forbidden; it is not the governing answer.

For an exact binary boundary,0.875=7/8 and0.125=1/8. The displayed absolute
subtraction equals the allowance exactly and the inclusive comparison is **true**.
This is the boundary used in the frozen comparison oracles. At h=1 with the
stored default allowance, the left side is0 and the comparison is **true**.
At the next lower binary64 neighbor of0.98, the difference numerator is
5764607523034272 over2^58 and the result is **false**; at the next higher neighbor,
it is5764607523034208 over2^58 and the result is **true**. Thus the witnesses cover
the actual representable boundary without inventing a tolerance.

These booleans describe only the full-command subexpression. For Rules3,13 and19,
the second temperature comparison and every eligibility/timing gate still apply.
Rules4,14 and20 also retain their applicable modes and temporal gates. They do not
assert that a physical actuator at a label of98 percent is faulty or healthy.

`operands.json` records literals, hexadecimal identities and the independent
integer derivation. No numerical APAR implementation or expression evaluator was
used to author its expected comparisons. Manifest hashes bind only this addendum;
the original complete manifest remains immutable.
