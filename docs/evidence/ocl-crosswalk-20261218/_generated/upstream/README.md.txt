# Open Control Library

Are the heating and cooling valves on the same air handler both being told to open?
Start with an HVAC fault card, check what the signals mean, then run the same
examples the author used to test the rule. You can follow the first example
without installing anything.

## Start here

1. [Match two valve commands to a fault card](book/guides/bindings.md) and decide when you have enough data to report a result.
2. [Replay AHU-0016](book/guides/replay.md) and see which mistakes the tests catch.
3. [Work out a cooling airflow setpoint](book/guides/routines.md) using two Guideline 36-2018 reference routines.

<!-- repository-only -->
[Browse the released book](https://jscott3201.github.io/open-control-library/)
for fault cards, point dictionaries and troubleshooting playbooks. It follows
`main`; the guides above follow this checkout.
<!-- /repository-only -->

Contracts can change before 1.0.

## Find what you need

| Task | Where to go |
| --- | --- |
| Choose another rule | [Find a fault by equipment or ID](https://jscott3201.github.io/open-control-library/registry.html) across 137 rules in 14 families. See the [routine catalog](routines/README.md) for sequence examples. |
| Understand a point | The library dictionaries describe units, roles and equipment. [Open Control Ontology](https://github.com/jscott3201/open-control-ontology) defines extensions to the Brick vocabulary. |
| Execute a graph | [Open Control Engine](https://github.com/jscott3201/open-control-engine) runs the emitted CXF JSON-LD. For a Rust host, the [library data package](SCHEMA.md#the-data-package) supplies fault files. |
| Audit a result | Follow the [bundle contract](SCHEMA.md) from authored `graph.oce` through `vectors.json` to the engine’s `receipt.json`. |

**Verified** means the engine at `ENGINE_PIN` passed the supplied scenarios and
caught every listed deliberate mistake. The host still owns signal mapping,
quality, eligibility and suppression. Replay does not establish a field diagnosis,
standards conformance or permission to deploy a controller.

## Contribute

Read the [contributor guide](AGENTS.md) for the workflow and checks, or
[preview the book locally](book/README.md#local-preview).

## License

Licensed under either of

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE))
- MIT license ([LICENSE-MIT](LICENSE-MIT))

at your option. Unless you explicitly state otherwise, any contribution
intentionally submitted for inclusion in the work by you, as defined in the
Apache-2.0 license, shall be dual licensed as above, without any additional
terms or conditions.
