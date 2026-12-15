# Strict artifact comparison correction

Independent review found that the initial packaging harness used ordinary Python equality.
That can accept `true` as `1`, change metadata integer/Float64 types or hide signed zero.
No malformed native return was observed; the claimed comparison assurance was too strong.
The original 146 pinned paths and artifacts are preserved in a separate exact snapshot.

The corrected harness checks JSON scalar types, key sets, array order and finite Float64
bits. For the three duration counters only, integer literals in frozen expectations project
once into the API's Float64 domain. Raw and confirmed Booleans, nullable fields and exact
Source decimal strings cannot use numeric or text aliases. Seventeen independent negative
controls exercise those distinctions without introducing a fault-logic oracle.

The unchanged extracted crate again passed its 17 unit tests and all 1,769 frozen native
cases with the stronger comparison. All 81 metadata objects matched strictly; the actual
full-output SHA remained identical to the historical run. The unchanged installed CLI
also passed all 81 descriptions and its APAR golden with strict comparison. This overlay
supersedes only the historical comparison assurance, not its artifact or native results.
