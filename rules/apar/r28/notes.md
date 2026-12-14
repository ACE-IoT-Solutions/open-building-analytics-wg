# Operating context changes too often

The source comparison is `changes > maximum`, with published maximum6 in
NISTIR6964. A current context is one of the qualified APAR modes1–5, not a G36
operating state. Changes of classifier configuration or equipment identity are
not evidence of physical mode instability.

The named OBA policy requires occupied elapsed time and a complete continuous
known hour. Count real changes in `(t-3600,t]`; the initial known mode is a baseline.
Unknown context or a sampling discontinuity breaks that hour. Occupied delay and
hour history start concurrently. This rule has no EWMA, mode-delay or persistence
parameter; a known comparison directly supplies the confirmed result.

## Numeric example

The fault vector changes modes at60,120,180,240,300,360 and420 seconds. At3600,
all seven destination changes lie inside the left-open hour, and7>6 is true. At
3660 the first change is exactly at the excluded left edge, leaving6;6>6 is false.
The3600..3660 interval alone contributes60 covered/fault seconds. The final row
adds no duration. The fixture explicitly reduces only the occupancy delay.

## Inputs and limits

Use explicit controller occupied proof, qualified supplied or derived APAR mode
and the declared hardware ID. Required current evidence cannot be inferred from a
controller name or an unrelated mode enum. NISTIR 7365 Appendix 1 and other families use different defaults or counter
completion rules; no equivalence is asserted here. The governing source is
NISTIR 6964; the 7365 maximum 7 is a named variant, not this default.

The [source intake and crosswalk](../../../docs/evidence/apar-intake/README.md)
record the independent table and timing review. The native implementation is
absent: these figures and literal vectors demonstrate a contract, not execution.
