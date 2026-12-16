# Original additive percent operation-order edge record

Frozen separately from the original hand corpus, after its independent approval
and before any rule execution/candidate/SQL query. Pure Fraction/IEEE arithmetic
only. This is an exact PostgreSQL source-profile witness, not a pandas expectation.

RESET controls: confirm_min0, require_run_proof1, reset_err1,
reset_oat_ref20, reset_sat_at_ref12, reset_slope5.000001; poll_seconds300.
Own AHU roles and the earlier contract admission apply. OAT84 is an intentionally
synthetic finite discriminator; it is not a claim about plausible site weather.
Fan status1 and operating status1 at every row; fan command SQL NULL.

For each of three separate equipment relations use rows at UTC offsets0 and900s
from2026-12-15T00:00:00Z, with identical SAT/OAT at both rows. Each literal tuple
is (t,o,status,command,SAT,OAT):

- R-percent-edge-below: (0,1,1,N,14.200000639999997,84);
  (900,1,1,N,14.200000639999997,84).
- R-percent-edge-equal: (0,1,1,N,14.200000639999999,84);
  (900,1,1,N,14.200000639999999,84).
- R-percent-edge-above: (0,1,1,N,14.20000064,84);
  (900,1,1,N,14.20000064,84).

These three SAT text values map to adjacent binary64 numbers. Their hex values
are respectively0x1.c66667bdff547p+3,0x1.c66667bdff548p+3,
0x1.c66667bdff549p+3. H=[900,0], G=[0,0], A=[1,1], E=[900,900] for all.
Source R/C are [1,1] below, [0,0] equal and above. Global skip is false.
Exact summaries: below=(1/4,1/4,1/4,100); equal/above=(0,1/4,1/4,0).
Text source summaries use the corresponding F900/C900/A900 or F0/C900/A900
rows of summary-authority.md; they are already independently derived arithmetic.

The source current prediction is the same at both timestamps:
1. Numeric5.000001 /numeric100.0 ->0.05000001000000000000, scale20.
2. Numeric-to-binary64 ->0x1.99999ef7fd522p-5,
   exact3602880422472337/72057594037927936.
3. OAT84 minus reference20 ->64 exactly.
4. Coefficient times64 ->0x1.99999ef7fd522p+1,
   exact3602880422472337/1125899906842624.
5. Add12 ->0x1.e66667bdff548p+3 =15.200000639999999,
   exact1069604956536489/70368744177664.
   The unrounded target17113679304583825/1125899906842624 is precisely halfway
   between adjacent binary64 values. Lower significand ends hex8, even; choose it.
6. Equal-case SAT ->0x1.c66667bdff548p+3,
   exact999236212358825/70368744177664.
7. Absolute SAT-prediction ->exact1.0, hex0x1.0000000000000p+0.
   Strict residual>1 is false. Neighbor below gives1+2^-49 true; above gives
   1-2^-49 false. No tolerance or guessed decimal rounding changes the comparator.

Independent forbidden-order comparison, not an alternate source expectation:
float(5.000001) =0x1.40000431bde83p+2,
exact5629500660113027/1125899906842624. Dividing that float by100 rounds to
0x1.99999ef7fd523p-5 (the next float after the source coefficient), exact
7205760844944675/144115188075855872. Multiplying64 is exact, hex
0x1.99999ef7fd523p+1. Adding12 rounds to0x1.e66667bdff549p+3,
exact8556839652291913/562949953421312. Equal-case residual is then
562949953421313/562949953421312 =1+2^-49,
hex0x1.0000000000008p+0, giving true instead of source false. Alternate-order
raw triplet is [1,1,0]; source is [1,0,0]. All ops are separate nearest-even
binary64 operations. ieee-arithmetic.json records exact pre-round targets/errors
and midpoint inclusion checks so the outcome does not rest on decimal repr alone.

SQL percent5.000001 is not pandas ratio5.000001. A translated ratio input would
be.05000001; a full pandas runner additionally applies its distinct gate/startup
path. This arithmetic discriminator makes no whole-pipeline equivalence claim.
