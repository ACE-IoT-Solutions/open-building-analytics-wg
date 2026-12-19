# Independent direct-SI review of the original fourteen hand cases

No candidate/helper is invoked. All arithmetic below follows the literal original requests; original complete expectations and hashes remain unchanged. Profile annotation is separate. These rows alone do not select float, tie, parser or full-domain policies.

| Rule/kind | Selected native J quantities and direct comparison | Proxy |
|---|---|---|
| interval healthy | 36,000,000–36,000,000=0; 0<18,000,000 |0.0|
| interval fault | abs(72,000,000–36,000,000)=36,000,000>18,000,000 |720.0|
| interval boundary | abs(54,000,000–36,000,000)=18,000,000; strict comparison false |0.0|
| interval missing | Both-null history row is removed; no matched errors; NULL mean does not satisfy strict predicate |0.0|
| interval gap | 3601-second first hold invalid→0J; final provided36,000,000J retained. Errors36,000,000 and0; mean18,000,000 exactly |0.0|
| interval gate_off | Status/command0.0 have no operating-state gate; provided36,000,000J equals utility |0.0|
| interval irregular | W36000×600=21,600,000J; ×1200=43,200,000J; final provided36,000,000J. Errors14,400,000/7,200,000/0; mean7,200,000<18,000,000 |0.0|
| monthly healthy | BAS36,000,000J=bill36,000,000J |0.0|
| monthly fault | abs(72,000,000–36,000,000)/36,000,000×100=100>10 |720.0|
| monthly boundary | abs(39,600,000–36,000,000)/36,000,000×100=10; strict comparison false |0.0|
| monthly missing | No BAS month→0J; positive bill36,000,000J yields100%>10 |720.0|
| monthly gap | First fallback0J, final provided36,000,000J; sum36,000,000J equals bill |0.0|
| monthly gate_off | Original operating-status exemption; provided36,000,000J equals bill |0.0|
| monthly irregular | 21,600,000+43,200,000+36,000,000=100,800,000J equals bill100,800,000J |0.0|

All relevant timestamp differences are exactly600/1200/3601 seconds. Integer products and sums are below2^53. The monthly boundary's exact rational0.1 is not generally exactly binary64; the literal f64 operation nearest-even(0.1×100) lands on10.0, so the final strict predicate agrees here. This single identity is not generalized into a rounding policy. No SQL OID or Decimal display is treated as a native-Python oracle.
