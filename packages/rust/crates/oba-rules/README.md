# oba-rules

Native educational building analytics screening rules, with explicit missing values,
SI inputs and qualified per-family bindings. The bundled catalog includes unavailable
definitions; `require_native` distinguishes metadata availability from native execution.
These references are not commissioned controls or claims of standards compliance.

```rust
let cards = oba_rules::metadata();
assert!(!cards.is_empty());
let card = oba_rules::describe("g36.mzvav.fc01").unwrap();
assert_eq!(card["id"], "g36.mzvav.fc01");
```

Canonical batch and streaming APIs use `Inputs`, `Params`, `evaluate` and `RuleState`.
`PreparedRuleState` additionally provisions an explicit finite observation budget once:
its borrowed `try_step_ref(&Sample)` avoids heap allocations and deallocations after
initialization, including typed clock/capacity refusals. The caller retains/reuses its
input map; no rows, diagnostics or window anchors are dropped. This guarantee covers
only the16native canonical kernels and the provisioned budget, not unbounded streams
or arbitrary callbacks. Existing growing/owning APIs are unchanged. Owned `finish`,
initialization, serialization and caller logging remain outside that hotpath.
The separate retrospective Source profile uses `source_profile` typed clocks/cells
and exact decimal evidence. APAR uses `apar::evaluate` with an explicit qualified
context binding. Source and APAR cannot inherit canonical streaming or context.
No Python, SQL process, dataframe or numeric AST evaluator is required.

The crate contains its complete raw card inventory and APAR registry under `bundle/`.
The build reads only these crate-local files and verifies their recorded SHA256 values.
It never searches a consumer's directories for a repository checkout. Metadata does
not generate numerical predicates. Cargo installs dependencies under their own licenses.

In the maintained repository, `python scripts/sync_rust_package.py --check` compares
all bundle paths and exact bytes with authoritative rule cards, registry and notices.
`make lint` runs this check. After an intentional metadata change, run the script
without `--check`, inspect the generated diff and rerun validation. The crate includes exact frozen hand controls for its self-contained unit tests. Repository
integration harnesses requiring the full corpus are excluded from the archive; the external
acceptance driver separately checks every public native fixture.

Code is MIT; original authored card prose and figure data are CC BY 4.0. See `NOTICE`,
`bundle/LICENSE`, `bundle/docs/THIRD_PARTY_NOTICES.md` and retained source notices.

Six additional AHU source screens have a distinct qualified `screening_profile` API.
Call `evaluate_exact` with `ScreeningInput`, explicit parameters and the screening binding
for the exact five-field source result. `evaluate_for_plot` adds a timeline and rejects
unsupported absolute binary64 clock projections after native validation. Canonical streaming,
Source15 profile dispatch and APAR bindings remain separate. No optional role or proof
relationship is inferred from an available column.
