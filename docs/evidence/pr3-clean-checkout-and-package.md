# Clean checkout and isolated Python distribution receipt

Verified 2026-12-13. The clean-checkout portion targets PR3 commit
`9117aeed7372ca661aeeb22f8ddbeaf09332c89e`, not an unstated future revision.
An initial missing-license finding was then fixed in the active package source and verified
separately. The outside-checkout receipts were written before this document.

## Fresh worktree

Detached worktree: `/tmp/oba-pr3-clean-9117aee`.

- `uv sync --locked` succeeds; a separately captured confirmation returns exit0.
- Pytest with the project's disposable PostgreSQL DSN collects287 cases: **286 passed,1 skipped**.
  The skip is retained from the legacy suite, not reported as an executed passing test.
- `git status --porcelain` is empty after synchronization, tests and package builds.
- `git ls-files` contains no `__pycache__`, `.pyc`, `.claude-flow` or `.hive-mind` artifacts.
- The detached worktree remains unchanged after the later active-source packaging fix.

Commands were run in that worktree, with build output directed outside it:

```sh
uv sync --locked
OBA_POSTGRES_DSN=postgresql://acedrew@127.0.0.1:55432/postgres uv run pytest
uv build --package open-building-analytics --wheel --out-dir /tmp/oba-pr3-verification-9117aee/direct-wheel
uv build --package open-building-analytics --sdist --out-dir /tmp/oba-pr3-verification-9117aee/source-dist
```

The source archive was extracted into the external receipt directory and built into a second
wheel. Both initial wheels contained the same files and three bundled cards, but no license or
notice files. That concrete distribution defect was corrected rather than deferred to release.

## Packaging fix and rebuilt artifacts

The Python package now declares the PEP639 expression `MIT AND CC-BY-4.0` and explicit
`license-files = ["LICENSE", "NOTICE"]`. The package-local LICENSE is byte-for-byte identical
to the canonical root MIT license. NOTICE distinguishes original code from original authored
card prose/figure data, credits public witnesses, and states that runtime dependencies are
installed separately. It does not claim to redistribute ASHRAE clause text or third-party rules.

Direct wheel, sdist and wheel rebuilt from the extracted sdist all succeed. Both fixed wheels:

- Contain all three canonical cards under `open_building_analytics/data/`.
- Include exact LICENSE and NOTICE files under `.dist-info/licenses/`.
- Declare the SPDX expression and both `License-File` headers in METADATA.
- Have identical bytes: SHA256
  `7f5c7e2b2c6255aadd4453533cf266b546f4ae7d1ef9ce942e1e144ca0c053fc`.

An isolated temporary source copy with a deliberately changed package LICENSE fails to build
with the expected canonical-license mismatch error. The real root license was never modified.

## Installed wheel outside every checkout

Installed the wheel rebuilt from the fixed sdist into an independent Python3.13 virtual environment.
Ran the smoke from `/tmp/oba-pr3-smoke-outside`, with PYTHONPATH and VIRTUAL_ENV removed.

- The imported module is inside the isolated environment's site-packages.
- Source-checkout discovery explicitly fails; bundled-card discovery succeeds.
- `list_rules()` returns the three slice ids; `describe()` returns FC1 revision6/spec0.1.0.
- `run()` evaluates two authored UTC samples using only installed package data. Pressure100Pa is
  below250−25Pa and fan command100% exceeds99−5%; with averaging/confirmation explicitly zero,
  the held60-second interval produces raw/confirmed true and exactly60 fault/covered/active seconds.
- Installed distribution metadata exposes both license files and the expected SPDX expression.

Logs, initial/final JSON receipts, artifact hashes, drift-probe output and complete smoke results
are retained outside the checkout in `/tmp/oba-pr3-verification-9117aee/` and its `fixed/` directory.
The fixed receipt includes source-file hashes to bind the pre-commit package fix precisely.
Python conformance was refreshed after the package metadata/hook change: **71/71**.

This verifies the named checkout and Python artifact routes. It does not claim a registry
reservation, PyPI publication or completion of other language releases.
