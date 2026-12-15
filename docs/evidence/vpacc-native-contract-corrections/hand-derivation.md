# Independent forcezero discriminator

Frozen before any VPACC native candidate exists. This is an educational hand fixture.
The history contains 67 observations at seconds0,60,...,3960, all occupied, command100%,
and both temperature cells missing. Commissioning mu5/sigma1/kPlus3/kMinus3/hPlus5/hMinus5
is explicit; it is not a source default.

Rows before3600 are warmup: error/z/raw/confirmed unknown, sums0. At3600 and each
remaining observation, the valid positive command forces error and both sums0, zunknown,
raw=confirmed=false. Missing temperature cells are irrelevant on this branch.

The incorrect operation (0-5)/1=-5 would instead produce lower increments -5+3=-2;
its third eligible value -6 crosses the strict lower limit-5. This distinguishes it
from the older mu2/k3 example, where erroneous normalization still clamps tozero.

All66 occupied intervals contribute3960active seconds. The six intervals beginning
3600 through3900 contribute360covered seconds. No interval is faulted. The final
3960observation has no future hold. The held summary is pass/nullreason.

These scalar calculations and literal arrays were authored directly, with no evaluator.
