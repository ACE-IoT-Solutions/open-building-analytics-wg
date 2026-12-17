# Standalone crate test fixtures

The first extracted `oba-rules` crate test run passed 180 unit tests and failed
47 because tests reached outside the crate for repository evidence or invoked a
repository-only Python fixture preparer. The original failed crate and log remain
in `/tmp/oba-aggregate-authority-rust-sdk-20261217/consumer-first`.

`scripts/rust_package/test_fixtures.py` copies literal source and independent hand
fixtures into the crate's `_generated/test-fixtures`, and records every byte hash.
It restores the old CHW metadata from its already pinned historical archive. It
never evaluates a detector, derives an expectation, or replaces an original asset.
`make lint` checks those copies. Binary malformed-JSON requests are retained as
binary files. The Rust tests read these shipped fixtures; physical metadata
controls clone the existing package bundle into disposable directories. No Python
interpreter is required for extracted-crate tests.

A development run first identified 29 missing binary requests; those original
bytes are now copied too. The resulting workspace run passes all 227 unit tests
and the integration tests. All scientific assertions and expected results remain
unchanged. These runs establish fixture wiring and regression evidence, not new
independent scientific cases.

One CHW candidate test file is itself pinned as historical source evidence.
Changing its fixture path requires a separately reviewed historical-witness
amendment before the final packaged test run. The first failed build guard is
preserved in `/tmp/oba-rust-portable-fixtures-first-tests-20261217.log`.

The first complete portable package passed all 227 packaged unit tests and the
3,405-case external consumer, but its 10,545,974-byte archive exceeded the registry
budget. The fixture copier now follows the test readers' explicit data patterns,
retaining every used input/expectation and the complete historical metadata
fixture. It drops 655 unused duplicate intake/receipt/expected files from the
*generated crate copies* only, after verifying their existing inventory hashes;
all originals remain in docs. The resulting archive is 10,301,401 bytes, below
10 MiB. The final extracted artifact must pass the same tests again. The package
acceptance command now enforces the size budget before testing. See the
[Cargo publishing guide](https://doc.rust-lang.org/cargo/reference/publishing.html)
and [registry maintainer's size clarification](https://github.com/rust-lang/crates.io/discussions/15115).
