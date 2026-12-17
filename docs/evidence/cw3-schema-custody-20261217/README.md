# Current metadata reader and historical custody

All 121 current cards and vector fixtures pass validation after two tooling corrections.
No card, native detector, vector expectation or scientific authority bytes changed.

The card reader now tries JSON before YAML. JSON cards can contain `5e-324`, the smallest positive binary64 number; the YAML reader interpreted that valid JSON token as text. The focused test checks its exact bits and negative zero, while retaining non-JSON YAML support. Logic presentation uses the same reader.

The historical custody chain now recognizes only the complete reviewed specification 0.7 schema and returns its exact pinned preimage before applying older projections. The [receipt](_generated/receipt.json) pins both complete witnesses. Unknown schema mutations remain visible and fail historical checks; the original protected source inventories are unchanged.

Source lint, types, all 26 focused metadata tests, and the full card/vector validator pass. First failing output and corrected results are retained under `_generated`. This validates metadata, not native execution or current-source result reports. Capability admission remains a separate step.
