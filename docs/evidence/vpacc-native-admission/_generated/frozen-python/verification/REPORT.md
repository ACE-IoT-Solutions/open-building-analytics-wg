# Source-derived developer verification, before held replay

No held histories, expected outputs, prior tests or sibling candidate code were
read or executed. There is no conformance claim.

- CPython 3.13.14 local uv environment, pandas 2.3.3, NumPy 2.3.5.
- Initial and final source-derived experiment runs: 13 passed.
- Initial Ruff: nine issues (four import ordering and five line lengths).
  Authored files were reformatted; approved primitive copies were excluded from
  mutation. Final Ruff passes.
- Initial pyrefly: nine errors, from the inherited global interpreter's missing
  NumPy/pandas and an overly narrow local diagnostics dictionary inference.
  Selected the candidate's local interpreter and annotated the heterogeneous
  diagnostics mapping. Final pyrefly reports zero errors.
- CLI smoke exercises unknown-ID priority over overflow, structural omission
  before frame access, and rejection of non-JSON NaN syntax.

All initial failures and final outputs are retained beside this report. No
candidate execution, dependency setup, lint, type checking or hashing occurred
during Root's browser timing quiet window. Root explicitly released the window
before setup and checks began. The approved primitive files remain verbatim.
