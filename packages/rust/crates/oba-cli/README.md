# oba-cli

Command line entry points for the separately packaged `oba-rules` native library.
Install the matching released version with `cargo install oba-cli --version 0.1.0`.
The binary embeds its card catalog and APAR registry through the exact versioned
library dependency; ordinary metadata/APAR commands do not require a checkout.

```sh
oba-cli list
oba-cli describe --rule g36.mzvav.fc01
oba-cli apar --rule apar.r25 --input observations.csv --binding qualified-binding.json
```

An APAR binding must explicitly qualify occupancy, equipment, context and tolerances.
A Source profile is a different retrospective contract; a canonical rule does not
infer its bindings or timing. Metadata lists unavailable definitions as well as native
rules. No command here proves a component failure or commissioning suitability.

The `conformance` developer command requires the maintained repository fixtures and
provenance inputs; it is not an installed fixture distribution or an independent
field-data calculator. Library consumers can use the typed canonical, Source and
APAR APIs directly. See the core package documentation for those boundaries.

This CLI is MIT licensed; see `LICENSE`. The core dependency includes its own
MIT/CC BY 4.0 attribution and retained third-party notices. Registry publication
and name availability are separate release steps, not performed by a package build.

`oba-cli schedule-runtime --rule openfdd.sched-1 [--request requests.jsonl]` reads
one strict source request per line (stdin when no path is supplied). Availability
is checked before opening a path or reading stdin. Draft schedule/runtime cards
remain unavailable until separately reviewed native admission. These are educational
reference screening rules, not commissioned controls.
