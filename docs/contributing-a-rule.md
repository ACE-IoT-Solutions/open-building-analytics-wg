# Contributing one rule

Start with one card, independent vectors and one native implementation. The other five languages
may remain explicitly unimplemented. A green language cell is separate from content review status;
one implemented language does not qualify a card for overall `verified` status.

Native kernels and stages are registered explicitly; a card's logic tree does not automatically
execute a new rule. Source families also have separate batch contracts. This guide describes the
registration points for a simple canonical Python contribution. It uses a **hypothetical**
`oba.ahu.pressure-above-limit` Python contribution; that rule is not an existing catalog entry.
It screens pressure above an author-chosen limit and makes no ASHRAE claim. Use Python 3.13,
uv, Rust through rustup, and Node.js 22 or later. Complete the [portal setup](../web/README.md#setup)
for the pinned wasm-pack tool, WASM target, npm dependencies and Chromium before the full web gate.
The [complete unregistered walkthrough](examples/contributor-rule/README.md) includes the card,
hand vectors and handwritten predicate. Its helper exports a private project and applies the four
Python edits below; it never registers the tutorial in this repository's catalog.

## 1. Propose and establish the witness

Open a proposal identifying equipment, the physical condition, source and existing variants.
Check the [inventory](plans/rule-inventory.md) and [source policy](content-source-policy.md).
Keep different equations, defaults or timing as separate cards linked by `variants`.

Register each witness in [spec/sources.json](../spec/sources.json): stable id, citation, URL,
licence, access date and the exact public document hash or repository commit. Identify the locator
supporting each equation and default. Open-FDD is an accepted representative source; the pinned
LBNL Buildings implementation can witness relevant control structure and operators. Their
implementation-specific semantics still need to be stated. Original engineering examples may
cite `oba-original`, but must not present an invented threshold as a standard's default.

Add original prose only. Do not commit copyrighted guideline PDFs, copied tables or clause text.
For third-party code or data, update [notices](THIRD_PARTY_NOTICES.md) and preserve its licence.

## 2. Author the card and teaching material

Use `rules/<family>/<local-directory>/card.yaml`. Validators discover exactly that two-directory
layout. For the hypothetical id above, use `rules/oba/ahu-pressure-above-limit/card.yaml`.
The family is `oba`; the stable id is `oba.ahu.pressure-above-limit`.

Use an existing card as a structural example, such as
[the original flatline card](../rules/oba/sensor-flatline/card.yaml). Cards currently use **JSON
syntax in a .yaml file**: YAML is the authoring format, but the Python loader, Rust build and portal
builder currently call JSON parsers. Do not introduce YAML-only syntax without updating those tools.

Replace the copied identity, source, equipment, applicability, parameter, logic, math, teaching,
figure and implementation fields; do not retain another rule's variants or claims. Start at
revision 1, status `draft`, and an empty reviewer list. Use the version in
[spec/VERSION](../spec/VERSION). The complete required shape is
[rule-card.schema.json](../spec/rule-card.schema.json).

For the example, declare two required roles:

| Role | Quantity | Unit |
|---|---|---|
| `discharge_air_static_pressure` | pressure | Pa |
| `supply_fan_operating_status` | status | 1 |

Both already exist in [the role register](../spec/roles/oba-roles.json). New roles require quantity,
canonical QUDT unit, value type, grounding and verified Brick/Haystack bindings. An unavailable exact
binding is null with a reason. Preserve vendored upstream files; add local `oba:` extensions and
update [ontology witnesses](../spec/ontologies/lock.json) when new terms are needed.

Read [evaluation semantics](../spec/semantics.md) before writing code. For this stateless example,
retain the current Python engine's common parameters and declare the following defaults explicitly:

| Parameter | Default | Example API range | Unit |
|---|---:|---|---|
| `limit` | 500 | 0–5000 | Pa |
| `confirmationSeconds` | 120 | 0–86400 | s |
| `holdoffSeconds` | 0 | 0–86400 | s |
| `maxGapSeconds` | 3600 | 1–86400 | s |
| `coverageFloor` | 0 | 0–1 | 1 |

Each parameter also needs label, description and `defaultSource`. Here the defaults and ranges are
`oba-original` choices. The example is instantaneous: `smoothing.roles=[]` and
`smoothing.secondsParameter=null`. Its pipeline names the common parameters above and uses the
required `supply_fan_operating_status` run-proof role. Do not carry over flatline's window/range
parameters or add G36's mode/test stages to this original rule accidentally.

The typed logic is:

```json
{
  "kind": "expression",
  "expression": {
    "op": "gt",
    "args": [
      {"role": "discharge_air_static_pressure"},
      {"parameter": "limit"}
    ]
  }
}
```

Write matching LaTeX, for example `p_d > p_{lim}`, and a symbol table with unit Pa. Bind the symbols
explicitly with `role: discharge_air_static_pressure` and `parameter: limit` for highlighting.
Do not generate executable Python from this tree; native code is teaching material.

Add `notes.md`: plain description, consequences without unsupported numerical claims, applicability,
input handling, worked arithmetic, likely causes, concrete next checks, tuning limits, variants and
provenance. The [rule-page checklist](plans/02-rule-catalog.md#definition-of-done-for-a-rule-page)
applies. Add:

- `figures/equipment.json`, using the existing AHU diagram vocabulary when appropriate; the current
  renderer is [AhuSchematic.vue](../web/src/components/AhuSchematic.vue), not a universal equipment renderer.
- `figures/logic.json`, generated from the typed tree with `scripts/logic_tools.py`.
- A timing figure reference such as `vectors/fault/expected.json`, and `workedExample: fault`.

All `figures[].path` values are relative to the rule directory. Implementation paths are relative
to the repository root. Keep authored files below 500 lines.

## 3. Derive vectors before implementing

Follow [vectors.md](../spec/vectors.md). Each `vectors/<case>/` contains `input.csv`, `case.json`
and `expected.json`. Use ordered UTC timestamps, canonical role columns, and empty CSV cells for
missing values. Expected arrays have one entry per original row; timer events may affect summary
durations without adding entries to those arrays.

The minimum kinds are healthy, fault, boundary, missing, gap, gate_off and irregular. Include each
required role missing independently and equality at every predicate boundary. Exercise defaults
at least once. Cover any selected smoothing, holdoff, mode, commissioning or coverage behavior.
Do not capture expected output from the new implementation and call it independent evidence.

For the hypothetical example, these small cases make the arithmetic inspectable. Unless specified,
use timestamps 0,60,120,180 seconds after an authored UTC start, pressure 501 Pa, fan status 1,
and no parameter overrides. The limit is 500 Pa and confirmation is 120 s.

| Case | Change | Expected raw / confirmed | Summary |
|---|---|---|---|
| healthy | Pressure 499 throughout | FFFF / FFFF | pass; fault 0, covered 180, active 180 s |
| fault | Baseline above | TTTT / FFTT | fault; 60, 180, 180 s |
| boundary | Pressure exactly 500 | FFFF / FFFF | pass; 0, 180, 180 s |
| missing-pressure | Empty pressure at t=60 | TNTT / FNFF | pass; 0, 120, 180 s |
| missing-status | Empty fan status at t=60 | TNTT / FNFF | pass; 0, 120, 120 s |
| gap | Times 0,60,4000,4060,4120,4180 | TTTTTT / FFFFTT | fault; 60, 240, 240 s |
| gate-off | Fan status 0 throughout | NNNN / NNNN | not_applicable/equipment_off; all durations 0 |
| irregular | Times 0,50,130,190 | TTTT / FFTT | fault; 60, 190, 190 s |

T/F/N mean JSON true/false/null, not those letters in the actual expected file. For fault/pass,
`reason` is null. Show the interval arithmetic in `basis.derivation`, use `basis.kind: hand-derived`
and `basis.source: oba-original`, and declare `tolerance.absoluteSeconds: 0` for these exact cases.
For example, the fault confirms at t=120; only [120,180) contributes 60 fault seconds. The last
sample has no forward duration. Have a second reviewer recompute the boundaries independently.

## 4. Implement and register one native language

### Python route

Create `packages/python/src/open_building_analytics/rules/oba/ahu/pressure_above_limit.py` with a
handwritten predicate:

```python
def predicate(values, params):
    return values["discharge_air_static_pressure"] > params["limit"]
```

Then edit [engine.py](../packages/python/src/open_building_analytics/engine.py) in **four** places:

1. Import it as `from .rules.oba.ahu.pressure_above_limit import predicate as pressure_above_limit`.
   Create the `oba/ahu/` directory; existing rule directories use Python namespace packages.
2. Add `"oba.ahu.pressure-above-limit": pressure_above_limit` to `PREDICATES`.
3. Add that id to `diagnostic_names`; `[]` is sufficient for this stateless example.
4. Add an explicit branch in `_predicate` before its current final flatline-specific `else`:

```python
elif rule_id == "oba.ahu.pressure-above-limit":
    pass  # Values are already finite; no rule-specific window preprocessing.
```

The existing final call through `PREDICATES` executes the predicate. Merely
adding a function or dictionary entry is insufficient: the current final `else` computes flatline
windows, and the diagnostic-name dictionary also requires a registered id. Keep the existing
rules' branches intact. Add focused tests under `packages/python/tests/core/` for error handling
or preprocessing not expressed by valid-input vectors. Add a comparison mutation to `MUTANTS` in
[scripts/vectors/mutants.py](../scripts/vectors/mutants.py); changing `>` to `>=` in this example
should be killed by the equality-boundary vector. Keep the existing mutants.

The common engine currently expects the four common parameters listed above and the exact
`supply_fan_operating_status` role. A different run-proof or preprocessing contract requires an
explicit engine change and tests; metadata alone does not implement it. The rule-card loader and
[wheel build hook](../packages/python/hatch_build.py) discover cards automatically, so no second
Python card list is maintained.

Set `implementations.python.path` to the new file, status `implemented`, and honest notes.
Leave Rust, SQL, R, Axon and CDL paths null and statuses `not_implemented`. An implementation's
status field is not a replacement for a fresh matrix result. For CDL, set `expressible:false` with
a concrete reason only when the algorithm truly cannot be represented; missing work is not that reason.

### If choosing Rust or SQL instead

The following are the actual integration points, not generated code:

| Language | Required registration and implementation changes |
|---|---|
| Rust | Add and export a handwritten module under [oba-rules/src/rules](../packages/rust/crates/oba-rules/src/rules/mod.rs). For a new shared-fold kind, update [settings](../packages/rust/crates/oba-rules/src/core/settings.rs), [core](../packages/rust/crates/oba-rules/src/core/mod.rs) and the [prepared API](../packages/rust/crates/oba-rules/src/prepared/mod.rs) as needed. Independent-window and source families have their own dispatch. Extend the explicit CLI vector-folder mapping in [main.rs](../packages/rust/crates/oba-cli/src/main.rs); an unknown claimed kernel fails. Synchronize the crate-local metadata bundle with `uv run python scripts/sync_rust_package.py`, rather than editing generated bundle files or adding checkout reads to `build.rs`. Test batch, public streaming support and prepared support according to the contract each actually exposes. Rebuild WASM if browser evaluation is intended. |
| SQL | Add native `.inputs.sql` and `.sql` files under `packages/sql/rules/`, following the [SQL contract](../packages/sql/README.md). Register the id/path in `RULES` in [harness/run.py](../packages/sql/harness/run.py), plus any new transport columns in `ROLES` and `PARAMETERS`. Keep predicate logic in SQL, not the Python harness. Verify the identical SQL on DuckDB and PostgreSQL; the matrix requires both. |

R, Axon and CDL also have working native implementations and maintained conformance producers;
their coverage differs by family. They are not empty scaffolds. For contributions in those languages:

- [R](../packages/r/README.md): write the native predicate and register its actual API/dispatch
  under `packages/r/R/`. Synchronize packaged cards with `packages/r/tools/sync-cards.R`, then run
  native tests, package checks and the conformance producer on the pinned current/previous runtimes.
- [Axon](../packages/axon/README.md): write numerical functions in `packages/axon/src/`, register
  the actual harness/family route and regenerate trusted bindings/Xeto metadata. The generator
  copies authored numerical bodies; it does not invent predicates. Build and run on pinned Haxall.
- [CDL](../packages/cdl/README.md): extend the typed compiler and explicit admission contract where
  required. Generated elementary-block graphs execute the numerical rule. Validate generated
  graphs with the pinned independent CLI and compare complete declared outputs. Mathematical
  expressibility alone does not admit an unimplemented execution profile.

Do not adapt a retrospective source family by projecting its full response into this tutorial's
canonical series. Preserve its named profile, input/binding gates, complete output and independent
source vectors. The language package's README and family contract define that integration path.

## 5. Publish truthful page capabilities

[build_content.py](../scripts/build_content.py) discovers the card, vectors, notes and implementation
paths automatically. Do not hand-edit generated portal JSON or add the new id to a separate page list.
Generated code snippets come from declared implementation paths. Missing languages remain visible
as missing; the page must not suggest that a Python snippet executes inside the browser.

The browser executes only Rust/WASM. [RulePage.vue](../web/src/components/RulePage.vue) mounts
`InteractiveExample` only when vectors exist, the Rust implementation has a source path, and its
status is not `not_implemented`. Otherwise it displays an explicit missing-Rust message while
keeping the worked vectors and available language implementations accessible.

For a Python-only contribution, preserve that guard and leave Rust metadata empty. Do not add a
fake Rust registry entry or call Python from JavaScript to make the example appear interactive.
The published conformance matrix separately reports current verification; deployment regenerates
that evidence before building the portal. Check the new page's static worked example and language
gaps, and use existing `web/browser/` tests when changing capability handling.

For a Python-only addition, leave Rust's kernel/CLI dispatch and SQL's `RULES` unchanged, while
synchronizing copied catalog metadata. Their runners continue to test the implementations they
actually provide; the new rule's cells remain `not implemented`. The Rust bundle discovers card
metadata through its synchronization tool, but that does not create a native kernel. The browser native-vector
selector uses the same Rust path/status admission rule; it excludes absent implementations, but a
card claiming Rust is still evaluated and fails if its kernel was not compiled or gives wrong results.

## 6. Validate, regenerate and review

Run from the repository root. For initial iteration, use a temporary result path so a partial
`--rules` run does not replace the full published Python report:

```sh
uv sync --locked
uv run python scripts/logic_tools.py rules/oba/ahu-pressure-above-limit/card.yaml --out rules/oba/ahu-pressure-above-limit/figures/logic.json
uv run python scripts/build_rule_index.py
uv run python scripts/validate_cards.py
uv run python scripts/validate_roles.py
uv run python scripts/check_sources.py
uv run python -m open_building_analytics.conformance --rules 'oba.ahu.pressure-above-limit' --out /tmp/oba-new-rule-python.json
uv run pytest packages/python/tests/core
uv run ruff format packages/python/src/open_building_analytics/engine.py packages/python/src/open_building_analytics/rules/oba/ahu/pressure_above_limit.py scripts/vectors/mutants.py
```

After the rule works, synchronize the Rust bundle and R card/source mirrors, then regenerate the
**complete** reports. Adding or changing any card or vector
invalidates every language's previous corpus digest, even if only one language implements the rule.
Existing R, Axon and CDL reports also become stale: `make conformance` does not refresh those
three producers. Use the package setup instructions above and record each actual runtime. A
passing old report or a narrower smoke check must not be relabeled as a new package qualification.
Use a disposable PostgreSQL database and set its DSN. If Docker is available, this optional service
matches CI's PostgreSQL major version without changing an existing database:

```sh
docker run --rm -d --name oba-rule-postgres -p 127.0.0.1:55432:5432 \
  -e POSTGRES_USER=oba -e POSTGRES_PASSWORD=oba -e POSTGRES_DB=oba postgres:17
docker exec oba-rule-postgres pg_isready -U oba -d oba
```

Wait until the readiness command reports that connections are accepted, then run the commands below.
This DSN matches the optional container's role, database and port. If reusing another disposable
service, substitute the role/database/port that actually exist rather than assuming an `oba` role:

```sh
export OBA_POSTGRES_DSN=postgresql://oba:oba@localhost:55432/oba
uv run python scripts/sync_rust_package.py
Rscript packages/r/tools/sync-cards.R .
make lint test cards
OBA_RULE_R_LIB="$(mktemp -d /tmp/oba-rule-r-lib.XXXXXX)"
R CMD INSTALL --library="$OBA_RULE_R_LIB" packages/r
R_LIBS="$OBA_RULE_R_LIB${R_LIBS:+:$R_LIBS}" Rscript packages/r/conformance/run.R --root . --rules '*' --out conformance/results/r.json
make axon
make cdl OBA_CDL_CLI=/tmp/oba-cdl-cli/bin/cdl
make conformance
npm --prefix web run content
make web
```

If you started the optional container, stop it afterward with `docker stop oba-rule-postgres`.
A system PostgreSQL installation is also suitable; use its own disposable database and DSN.

The commands assume the package toolchains and dependencies are installed, including the pinned
CDL CLI described in its README. The R library is private to this contribution, while existing
dependency libraries remain searchable. Its ordinary producer does not replace the required
current/previous-runtime package checks. Retain the current R report under
`conformance/results/r.json`; its previous-runtime report stays separate. If using an isolated
container context, verify its synchronized source digest equals the intended repository root
before promoting the report. Run R metadata synchronization for that root before building it.

`make conformance` runs Python, native Rust, DuckDB and the PostgreSQL portability check, refreshes
the maintained Python/Rust named-profile reports and then builds
[conformance.json](../web/public/conformance.json) and [the matrix](../conformance/matrix.md).
It consumes the R, Axon and CDL reports already present. It does not fabricate adapters for
missing implementations. The matrix artifacts are written before
failure: any `failing` cell gives a nonzero exit, while honest missing/inexpressible language gaps
remain successful. The Python runner skips declared `not_implemented` cards but does not skip an
unknown id that claims an implementation. For targeted package commands, see
[conformance/README.md](../conformance/README.md). If schema changes were necessary, run
`npm --prefix web run types:generate` before the web gate; generated types are checked read-only in CI.
For Rust API changes, run `uv run python scripts/check_rust_types.py` to update Rust-generated
TypeScript before its `--check` gate. A standalone web typecheck in a fresh checkout also needs
`web/pkg/`; `make web` generates that WASM package before typechecking.

Inspect the new page at `#rules/oba.ahu.pressure-above-limit`: source and review badges, SI/display
units, symbol highlights, diagrams, readable notes, worked example, downloads, native code and honest
language gaps. Check that existing rules still pass. Attach command output and a page screenshot to
one feature PR; separate any move-only changes.

Increment the card revision for logic, parameter/default or vector changes. Keep it `draft` until
independent source/content review is recorded; `reviewed` does not require every language. Overall
`verified` additionally requires at least two fresh passing native language cells and is enforced
by the card validator. A one-language contribution should not claim that state. The roadmap's
remaining family targets remain targets until actual cards and evidence meet them.
