# Learning portal

Vue 3, TypeScript, Vite and SCSS. Workstream W in [the portal plan](../docs/plans/03-learning-portal.md).
The current catalog and scoped implementation evidence are listed in the
[conformance matrix](../conformance/matrix.md). Wider catalog, source review and publication work
remain on the roadmap. Browser evaluation uses the native Rust engine in a Web Worker.

## Setup

Use Node.js 22 or later, Python 3.13 with uv, and Rust through rustup. From the repository root:

```sh
uv sync --locked
rustup target add wasm32-unknown-unknown
cargo install wasm-pack --version 0.15.1 --locked
npm ci --prefix web
cd web
npx playwright install chromium
```

Linux CI uses `npx playwright install --with-deps chromium` to install browser system libraries.

## Build and verify

From the repository root, `make web` builds WASM, checks Rust-to-TypeScript declarations, generates
content and notices, checks types, unit tests, lint and formatting, builds the static site and runs
the Chromium acceptance tests. The WASM package under `web/pkg/` and site under `web/dist/` are
generated outputs and are ignored by Git.

The complete repository gate also needs a PostgreSQL service and its `OBA_POSTGRES_DSN`; follow
[the SQL contract and setup](../packages/sql/README.md), then run:

```sh
make lint cards test conformance web
```

`make conformance` refreshes Python, Rust, both SQL engines and six named Python/Rust profile
reports, then rebuilds the six-language matrix. R, Axon and CDL reports have their own runtime
commands; their saved reports must also match the current corpus. Cards retain source-review
state separately from implementation conformance.

For local UI iteration after `make wasm`:

```sh
cd web
npm run content
npm run dev
```

The hash router supports deep links such as `#rules/g36.mzvav.fc01` and `#conformance`.
Pages without an implementation show its reason; there is no JavaScript rule-engine fallback.

## Generated data

- `scripts/build_content.py` reads cards, source metadata, figures, implementation files and
  independent vectors. Its `--check` mode detects drift without writing. Public vector downloads
  preserve the original CSV and JSON bytes.
- `scripts/enrich-content.mjs` renders math and symbols with KaTeX, safely renders notes, and
  highlights source code with Shiki at build time. `--check` detects presentation drift.
- `npm run types:check` checks schema-generated content types. `npm run boundary:check` rejects
  browser-side rule evaluation and direct WASM imports outside the worker.
- `scripts/sync_dependency_notices.py --web-only` assembles the notices shipped with the site.

The original theme is MIT licensed. The owner chose original styling instead of redistributing
the sibling ACE Visual System stylesheet; its unchanged upstream terms are not assumed here.
The provenance check records that no ACE stylesheet is distributed.

## Browser evidence and deployment

`make web` prepares the source-pinned browser fixtures before running Playwright serially against
the production build. Preparation checks all 253 original SZVAV responses with the matching native
CLI, expands frozen independent hand data, and restores hash-checked historical diagnostic and
complete-response byte witnesses. Historical native bytes establish regression parity; they do not
supply new independent expected values. The owned fixture directory is printed in the build log
and retained for inspection. The preview uses the already validated dist without rebuilding it.

To run browser acceptance separately after a current production build and `cargo build -p oba-cli --locked`,
run from `web/`:

```sh
OBA_PLAYWRIGHT_USE_DIST=1 uv run python ../scripts/szvav_package/browser_inputs.py --rust-cli ../target/debug/oba-cli --playwright
```

The acceptance suite covers actual production workers, fresh scoped Python diagnostic parity,
both themes, serious/critical axe checks, keyboard language tabs, copy/download actions, symbol
links, sparse timer bands and conformance metadata. The warm worker
benchmark keeps its 5 ms p95 budget for 2,000 samples; run timing-sensitive checks serially.

The deploy workflow builds from the `deploy` branch and publishes a GitHub Pages artifact.
Deployment is verified separately from a local build. No analytics or quiz receiver is configured;
interactive evaluation and worked-example data stay in the browser.
