# Rust package changes

## Unreleased

- Bundle exact card metadata, the APAR registry, retained notices and frozen unit-test
  controls so the core crate builds and tests outside a repository checkout.
- Check the mirror against authoritative repository inputs and include it in Rust provenance.
- Declare the CLI's exact core version and verify an external installed artifact.

These packaging changes preserve numerical kernels and public evaluation contracts.
Registry publication remains a separate release step.
