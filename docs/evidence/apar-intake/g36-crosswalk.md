# Physical-idea crosswalk, not rule equivalence

APAR modes, input processing, allowances, boundaries and timings retain their own
contract. An analogous physical idea does not make the expressions or verdicts
interchangeable. “None” means no corresponding condition in the current fifteen
G36 cards, not an assertion that G36 has no relevant control requirement.

| APAR | Closest G36 card | Shared physical question / important difference |
|---|---|---|
|r01 |fc05 |Did the heating path add enough temperature rise? APAR strict low comparison vs G36 inclusive error-adjusted sides. |
|r02 |fc06 |Is estimated outdoor fraction near required minimum? APAR normalized target/EWMA ratio; G36 current thermal ratio with separate averaged separation/active-flow target. |
|r03 |fc07 |Full heating command with unresolved SAT target error; different inclusive boundary/command allowance. |
|r04 |Related fc07 |Full heating capacity warning alone; no SAT-error requirement, so not an equivalent detection condition. |
|r05 |fc09 |Outdoor air too warm for free cooling at SAT target; different aggregate allowances. |
|r06 |None |Supply/zone-return comparison corrected for return-fan heat. |
|r07 |fc08 |Supply and mixed temperatures inconsistent in free cooling; APAR single allowance vs G36 RSS. |
|r08 |fc11 |Outdoor air unnecessarily cold while mechanically cooling at full outdoor air. |
|r09 |None |Fixed changeover high limit in full-outdoor mechanical mode, not the G36 SAT-target comparison. |
|r10 |fc10 |Mixed temperature inconsistent with outdoor temperature at full outdoor air; APAR single allowance vs RSS. |
|r11 |fc12 |Cooling path unexpectedly raises supply temperature; strict APAR comparison vs inclusive G36 sides. |
|r12 |None |Supply/return-zone comparison with return-fan correction. |
|r13 |fc13 |Full cooling command with SAT target error; APAR includes equality. |
|r14 |Related fc13 |Full cooling capacity warning without target-error criterion. |
|r15 |None |Outdoor air below fixed economizer changeover while operating at minimum outdoor air. |
|r16 |fc12 |Cooling-path temperature rise, evaluated in APAR minimum-outdoor mode. |
|r17 |None |Supply/return-zone comparison with return-fan correction. |
|r18 |fc06 |Minimum-outdoor fraction mismatch, using the explicitly later-corroborated Rule18 completion. |
|r19 |fc13 |Full cooling with SAT error, APAR minimum-outdoor mode. |
|r20 |Related fc13 |Full cooling warning without target-error criterion. |
|r21 |None |Simultaneous heating, cooling and intermediate mixing control. |
|r22 |None |Simultaneous commanded heating and cooling. |
|r23 |None |Heating with mixing beyond minimum-reference demand. |
|r24 |None |Mechanical cooling with intermediate mixing demand in residual mode. |
|r25 |Related fc07/fc13 |General supply-target mismatch; no full-valve prerequisite. |
|r26 |fc02 |Mixed temperature below physical mixing envelope; APAR raw min then one allowance, G36 adjusts each sensor before min. |
|r27 |fc03 |Mixed temperature above mixing envelope; same adjustment distinction. |
|r28 |fc04 |Excessive operating-mode changes; different classifiers, defaults and timing/context policies. |
