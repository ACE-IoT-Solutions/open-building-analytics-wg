# Authored utility teaching proposal

These educational screens compare a scoped BAS meter with utility records. They do not commission controls. UTIL-INTERVAL takes the mean absolute difference of exact-timestamp matches. Every duplicate match participates. UTIL-MONTHLY compares UTC calendar-month energy to each bill; duplicate bills remain separate observations.

BAS energy takes precedence over integrated power. The fallback allocates an entire qualifying interval to its starting row; it does not split across calendar boundaries. There is no final hold. Rows with both inputs missing are removed before the next timestamp is selected. Both roles are optional, which does not establish measured coverage when neither is present.

The number 720 is the original fixed proxy. It is not elapsed fault duration or observed monthly coverage. Monthly duplicate bills may increase the proxy beyond720. Empty monthly bills produce a null proxy. Neither null nor zero authorizes an invented PASS/healthy state.

Canonical SI policy A first divides selected energy J by3600000 and selected power W by1000, then preserves the original kernel operation order. Interval MAE threshold J is likewise divided before comparison. Percent thresholds remain percent. These checked float8 operations can underflow and change rounding, so source-unit qualification alone does not qualify this adapter.

History electric_energy is a provided amount used directly at its timestamp. It is never differenced as a cumulative meter counter; a final row or an overgap does not invalidate a present amount. The power role is a different, separately selected forward-hold fallback. Utility interval energy is an amount associated with an exact matching timestamp; the source does not define a complete bin duration or start/end convention. Monthly bill energy instead belongs to the supplied billing-period label. Quantity and SI unit identity do not prove temporal or cumulative-meter ontology equivalence. No new range or interval-completeness gate is implied.

## Conformance scope

This named aggregate profile targetsLevel1 with complete typed output checks. The original metric has no meaningfulraw/confirmedseries; genericLevel2 is notsatisfied by relabeling summaries. Python owns transport and physicalgates; PostgreSQL owns allnative scientificarithmetic. Public activation and actual artifact verification are separate from private qualification.
