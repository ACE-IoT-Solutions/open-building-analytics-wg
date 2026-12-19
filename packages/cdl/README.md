# Native CDL/CXF package

The typed-card compiler builds standard elementary-block graphs for all fifteen
G36 multi-zone conditions and sensor flatline. Published `cdl-model`, `cdl-cxf`,
`cdl-blocks` and `cdl-exec` are locked to0.2.0 in this standalone Cargo workspace.
Fault predicates, averaging, timers, validity and summary arithmetic execute in
those graphs. Python handles transport and evidence; the Rust host handles
finite ingress, graph execution and output projection. No host fault-AST
interpreter supplies the answers. Original predicates/cards/goldens remain the
independent specification.

Run from the repository root:

```
cargo install cdl-cli --version '=0.2.0' --locked --root /tmp/oba-cdl-cli
make cdl OBA_CDL_CLI=/tmp/oba-cdl-cli/bin/cdl
uv run python -m packages.cdl.generator.run --root . \
  --artifacts packages/cdl/build/example run --rule g36.mzvav.fc01 \
  --input rules/g36.mzvav/fc01/vectors/fault/input.csv \
  --out packages/cdl/build/example.json
```

The normal generated conformance command is `python -m packages.cdl.generator.run`
with `--root .`, the `conformance` subcommand and `--out`. It honors declared
capabilities. Candidate flags are explicit historical/debug replay modes and
must not be used to claim new capabilities. The older `packages.cdl.runner`
retains the three handwritten builders and its candidate mode is scoped to
those three IDs. The five literal pre-generation hand cases remain separate.

Each input role has a real SI value and Boolean validity connector. Explicit
source observation clocks and authorized control events are transported; the
compiler does not invent ordinary confirmation deadlines. The batch profile
uses a fixed engine step with explicit physical clock/interval inputs. FC1
supports variable observation times; counter/flatline replay requires integral
millisecond clocks. Bounded projections reject more than1,000,000 rows or
unsupported slot counts (maximum4096), finer unsupported clocks and unsafe
bindings instead of fabricating assessments. This is a bounded batch profile,
not a general unbounded streaming API or every finite-parameter combination.

Semantic graphs retain the supported FC1 pressure-allowance reference. Other
compiled profile parameters carry rebuild requirements; edits require a new
compiler invocation. Both semantic and elaborated graphs are independently
validated by the published CLI. The [operator mapping](docs/operator-mapping.md)
explains the standard blocks and supported scope. This package-local mapping
path follows the explicit CDL2 workplan requirement.

`rules/` contains sixteen default semantic/execution graph pairs. These are
configuration exports, not additional golden cases. `rules/handbuilt/` preserves
the original three hand-built pairs and default-profile data byte-for-byte.
The original hand-default export writes under `build/` and cannot overwrite
those preserved artifacts. Modelica emission uses the semantic graphs and writes
sixteen `.mo` files under `modelica/generated/` with SI connectors and pinned
Buildings usage. Its independent translation/roundtrip evidence is separate
from numerical CDL conformance. Bare modelica-json2.0.0 loses final constraints;
full constraint recovery and editor stylesheet integration remain explicit
phase gates until their separately reviewed fixes are admitted.

Canonical evidence uses only a locked Cargo-produced main binary, copied into
per-run custody and hashed before/after execution. Symmetric selected/runtime
source sets, executing CLI bytes, helper/schema bytes, complete unique case IDs,
result/counter agreement and stable source/corpus checks precede report writes.
Verification-only native traces require the complete requested identity set and
compare raw, confirmed, summaries, diagnostics and original/hidden-event time
series. These are trusted local artifact-integrity checks, not hostile-toolchain
attestation. Generated artifacts and cached tools live under ignored `build/`.

[Prior-art review](../../docs/evidence/cdl-prior-art.md) records reuse and public
source scope. Dependency licenses/notices are retained verbatim under `licenses/`;
original code is MIT, original teaching prose/figures CC BY4.0. Maintainer
outreach and other owner-held actions remain pending. These are educational
reference screening rules, not commissioned controls or a compliance claim.

## Catalog compatibility

The support matrix labels the existing `expressible: false` entries **not
applicable** to CDL/CXF. They are outside the current support scope and have no
required conformance cases. Their recorded technical reasons and historical work
are retained. This policy does not exclude all buffering or stateful logic: the
sixteen existing G36 AHU and sensor-flatline implementations remain in scope.
The legacy card field is retained for compatibility; it is not a claim that the
strategy is mathematically impossible in every CDL implementation.

Schema 0.3 metadata includes the separate pinned Open-FDD PostgreSQL source
profile. Catalog/list/describe operations expose its definitions alongside the
canonical 0.2 cards; a definition is not a native implementation claim. Native
execution in this package remains the canonical 16-rule set. Source-profile
execution fails explicitly until a handwritten kernel and its evidence are
admitted. Declared unavailable cards are excluded from native conformance; a
claimed capability without a kernel must fail.
