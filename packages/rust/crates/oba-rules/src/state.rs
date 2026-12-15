use crate::{
    core,
    independent::{IndependentState, MixedAirState},
    Inputs, Params, RuleOutput, Sample, SampleOutput,
};
/// Streaming rule dispatch; each batch path uses the same underlying private fold.
pub enum RuleState {
    /// Original three-rule fold, preserving legacy behavior and public core::State.
    Legacy(Box<core::State>),
    /// Independent-window mixed-air conditions.
    MixedAir(Box<MixedAirState>),
    /// Other independent-window conditions, including supplied-state heating applicability.
    Independent(Box<IndependentState>),
}
impl RuleState {
    /// Validate a known rule and compile its native state once.
    pub fn new(id: &str, params: &Params) -> Result<Self, String> {
        if crate::catalog_card(id)?["pipeline"].get("economizerScreening").is_some() {
            crate::require_native(id)?;
            return Err("batch_only: use economizer_screening::evaluate with explicit economizerBinding and retrospective exact batch evaluation".into());
        }
        if crate::describe(id)?["pipeline"].get("aircx").is_some() {
            crate::aircx::preflight(id).map_err(|error| error.to_string())?;
            return Err("batch_only: use aircx::evaluate_condition with explicit aircx_binding and completed-window output".into());
