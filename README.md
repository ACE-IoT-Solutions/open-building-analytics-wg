# Open Building Analytics

An educational rule library and learning portal for building fault detection. Rule cards describe
inputs, assumptions, equations, provenance and worked examples. Shared, independently derived
vectors check native implementations across languages.

ACE IoT Solutions has spearheaded this work and currently coordinates the repository. We welcome
individual contributors and collaboration with other organizations. See [coordination and
contribution](docs/governance.md) for the review process and ways to take part.

The roadmap is in [docs/plans](docs/plans/README.md). The work is under development; see the
conformance report for measured implementation coverage. These are reference screening rules,
not commissioned controls or a claim of compliance with a standard.

## Repository

| Area | Purpose |
|---|---|
| [spec](spec/README.md) | Language-neutral rule cards, roles, units and semantics |
| [rules](rules) | Cards, teaching material and golden vectors |
| [Python](packages/python) | SI evaluator and preserved historical API |
| [Rust](packages/rust) | Native kernels, WebAssembly and CLI |
| [SQL](packages/sql) | Database-native rules and harness |
| [R](packages/r) | Native R package |
| [Axon](packages/axon) | Xeto functions and Fantom integration |
| [CDL](packages/cdl) | CDL/CXF graphs and verification |
| [web](web) | Vue learning portal source |
| [conformance](conformance) | Runner contract and measured language matrix |

The portal is published at
[ACE IoT GitHub Pages](https://ace-iot-solutions.github.io/open-building-analytics-wg/).
The [public acceptance record](docs/evidence/fc13-fc15-live-acceptance.md) identifies the
verified fifteen-condition build and its actual HTTPS checks.

## Develop

Install Python 3.13 and uv, Rust 1.85 or newer, and Node.js with npm.

```sh
uv sync
make lint
make test
make conformance
make web
```

The native [R package](packages/r/README.md) implements all fifteen multi-zone G36 conditions
and flatline, plus operating-state classification and independent-window utilities. Both pinned
current and previous-minor runtimes pass clean package checks and the shared vectors;
[local evidence](docs/evidence/r/r2/native-r2.md) records the exact scope. Further families and
package distribution retain their own gates.

The cross-engine conformance gate needs PostgreSQL 14 or later and `OBA_POSTGRES_DSN`;
see the [SQL setup](packages/sql/README.md). The browser gate also needs the pinned WASM
builder, the Rust WASM target and Playwright Chromium; see [portal development](web/README.md).

The web gate also requires `cargo install wasm-pack --version 0.15.1 --locked` and Chromium
installed with `cd web && npx playwright install chromium`. Full conformance needs a disposable
PostgreSQL database: set `OBA_POSTGRES_DSN` as described in [the SQL guide](packages/sql/README.md).

Legacy imports through `open_building_analytics_wg` remain available; the maintained namespace is
`open_building_analytics`. Legacy algorithms retain their historical units and behavior and do not
claim conformance to the new SI specification.

To propose a rule, follow [the contributor guide](docs/contributing-a-rule.md). Preserve source
citations, author independent expected results, and show coverage in the matrix before requesting
review. Agent conventions are in [AGENTS.md](AGENTS.md).

Code is MIT licensed. Original prose and figures use CC BY 4.0; see
[the source policy](docs/content-source-policy.md) and
[third-party notices](docs/THIRD_PARTY_NOTICES.md) for exceptions.

The additive 0.2 [staged operand and input-eligibility contract](spec/staged-operands.md)
distinguishes current sensors from processed means without adding generated native logic.
