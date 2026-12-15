# Source attribution correction and baseline identity controls

This addendum preserves both historical freezes: source intake f57db1ba and
operational hand controls b4ba8d60. It changes no old input, expected value,
equation, source byte or implementation. It supersedes the attribution statements
identified below before any future card or kernel may be authored.

## Published deadband endpoints are inclusive

The actual PDF equations in NISTIR6964 §4.1.3, printed59/physical64, and
NISTIR6994 Eq5b, printed17/physical17, both put equality inside the zero-error
deadband: HSP<=Tzone<=CSP. The prior intake incorrectly relied on extracted text
that lost the relation's equality strokes. The endpoint-zero expectations were
correct; attributing them to a source gap filled solely by OBA continuity was not.
The author has now inspected both original PDF pages visually and confirms the
independent peer's finding. Neither source makes the ordered-boundary equality
unassigned. For equal valid heating/cooling targets, the coincident endpoint is
also covered by that inclusive zero branch.

Superseded attribution only:

- f57db1ba proposal.md and hand-basis.md passages describing strict interior
  deadband and unassigned target equality.
- f57db1ba policy-questions.json zone-boundaries attribution to a printed gap.
- b4ba8d60 contract.md phrase calling equality zero a continuity resolution.
- b4ba8d60 normalization.json heating-equality/cooling-equality explanation
  wherever it implies the equality result was absent from the source.

Use the inclusive source row as the authority for zero at either setpoint.
HSP<=CSP validation, missing-target handling and typed numerical admission remain
explicit OBA operational policies. The separate cold-zone sign correction remains
credited to6994 Eq5c; this equality correction does not alter that edition choice.

## Calibration must bind the error definition

An error's hardware, displayed channel label, unit and cadence alone do not make
its calibration transferable. A baseline trained on printed-positive cold-zone
error cannot normalize the selected corrected-signed error, and signed-airflow
statistics cannot normalize6994's absolute-airflow extension. Two literal negative
admission controls in controls.json freeze these refusals before any implementation.
They introduce no new numerical error or CUSUM expected arrays.

The old131 controls and all old source pins remain byte-exact. Source raster
inspection files remain outside the repository. No evaluator, fitter, source FDD
engine or expected-result generator was used for this addendum.
