# Independent binary64 transport worksheet (not predicate arithmetic)

Unexecuted literal worksheet. RN denotes IEEE binary64 round-to-nearest ties-even. Bindings explicitly declare source unit; no magnitude guessing. Display conversions happen before canonical admission, with original/effective bit witnesses and separate quality-invalid outcomes for nonfinite conversion. These controls do not replace HAND21 and never justify routing canonical predicates through Source ppm/%.

| ID | Declared input / exact operation | Expected effective bits/class | Integer/rational basis |
|---|---|---|---|
| C01 | fraction +0, identity | 0000000000000000 | identity |
| C02 | fraction -0, identity | 8000000000000000 | sign preserved |
| C03 | percent +50, /100 | 3fe0000000000000 (0.5) | 50/100=1/2 exact |
| C04 | ppm +500000, /1000000 | 3fe0000000000000 | 500000/1000000=1/2 exact |
| C05 | percent -0, /100 | 8000000000000000 | negative/positive sign XOR; zero |
| C06 | ppm minsubnormal 0000000000000001, /1000000 | 0000000000000000 | 2^-1074/10^6 is strictly below half-minsubnormal |
| C07 | percent negative minsubnormal 8000000000000001, /100 | 8000000000000000 | magnitude below2^-1075, preserve negative sign |
| C08 | ratio minsubnormal, *100 | 0000000000000064 | exact100*2^-1074, integer100=hex64 |
| C09 | ratio minsubnormal, *1000000 | 00000000000f4240 | exact1000000*2^-1074, hexF4240 |
| C10 | ratio maxfinite 7fefffffffffffff, *100 | 7ff0000000000000 (+Infinity) | maxfinite>2^1023; product>2^1029; overflow |
| C11 | ratio negative maxfinite ffefffffffffffff, *1000000 | fff0000000000000 (-Infinity) | same magnitude overflow with negative sign |
| C12 | percent minsubnormal /100, then *100 | 0000000000000000, differs original0001 | first roundszero; later scaling cannot recover |
| C13 | binary64 literal0.3 3fd3333333333333, *100 | 403e000000000000 (30) | 0.3=5404319552844595/2^54; product=30-5/2^52, error<halfULP30=2^-49 |
| C14 | binary64 literal0.6 3fe3333333333333, *100 | 404e000000000000 (60) | product=60-5/2^51, error<halfULP60=2^-48 |
| C15 | binary64 literal0.001 3f50624dd2f1a9fc, *1000000 | 408f400000000000 (1000) | 0.001=1152921504606847/2^60; product=1000+24000/2^60, error<halfULP1000=2^-44 |
| C16 | wire decimal0.3 versus canonical threshold same literal0.3 | equality, strict lower false | identical admitted binary64 bits, no scaling |
| C17 | direct temperature22+2 and22-2 | 24 and20 exactly; boundary false | small integer addition/subtraction exactly representable |
| C18 | confirmation input300s identity | 4072c00000000000 | exact integer300; no /60 or *60 operation in canonical rule |

Infinity in C10/C11 is the transport observation, not a permitted finite configuration value or a silently null/healthy cell. No Source profile input is rejected by these canonical-only rules. Broader adjacent-threshold conversion partitions need independent additions before supporting a display form not represented here; this packet claims these18 literal operations only. None has been executed.
