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
        crate::unitary_fcu::reject_generic(id)?;
        crate::unitary_szvav::reject_generic(id)?;
        crate::reset_trim::reject_generic(id)?;
        crate::schedule_runtime::reject_generic(id)?;
        crate::vpacc::reject_generic(id)?;
        if crate::economizer_screening::owns(id) {
            crate::economizer_screening::reject_generic(id)?;
        }
        if crate::describe(id)?["pipeline"].get("aircx").is_some() {
            crate::aircx::preflight(id).map_err(|error| error.to_string())?;
            return Err("batch_only: use aircx::evaluate_condition with explicit aircx_binding and completed-window output".into());
        }
        if crate::describe(id)?["pipeline"]
            .get("sourceScreening")
            .is_some()
        {
            crate::require_native(id)?;
            return Err("batch_only: Source screening requires explicit screening_binding and retrospective batch evaluation".into());
        }
        if crate::describe(id)?["pipeline"].get("apar").is_some() {
            crate::require_native(id)?;
            return Err(
                "batch_only: APAR requires explicit apar_binding and batch evaluation".into(),
            );
        }
        if crate::describe(id)?["pipeline"].get("profile").is_some() {
            return Err(
                "batch_only: Source profiles require retrospective batch evaluation".into(),
            );
        }
        crate::require_native(id)?;
        if matches!(id, "g36.mzvav.fc02" | "g36.mzvav.fc03") {
            Ok(Self::MixedAir(Box::new(MixedAirState::new(id, params)?)))
        } else if matches!(
            id,
            "g36.mzvav.fc05"
                | "g36.mzvav.fc06"
                | "g36.mzvav.fc07"
                | "g36.mzvav.fc08"
                | "g36.mzvav.fc09"
                | "g36.mzvav.fc10"
                | "g36.mzvav.fc11"
                | "g36.mzvav.fc12"
                | "g36.mzvav.fc13"
                | "g36.mzvav.fc14"
                | "g36.mzvav.fc15"
        ) {
            Ok(Self::Independent(Box::new(IndependentState::new(
                id, params,
            )?)))
        } else {
            Ok(Self::Legacy(Box::new(core::State::new(id, params)?)))
        }
    }
    /// Append one original role-named observation.
    pub fn step(&mut self, sample: Sample) -> Result<SampleOutput, String> {
        match self {
            Self::Legacy(s) => s.step(sample),
            Self::MixedAir(s) => s.step(sample),
            Self::Independent(s) => s.step(sample),
        }
    }
    pub(crate) fn reserve_steps(
        &mut self,
        count: usize,
        timeline: usize,
    ) -> Result<(), std::collections::TryReserveError> {
        match self {
            Self::Legacy(state) => state.reserve_steps(count, timeline),
            Self::MixedAir(state) | Self::Independent(state) => {
                state.reserve_steps(count, timeline)
            }
        }
    }
    pub(crate) fn step_ref(
        &mut self,
        sample: &Sample,
    ) -> Result<SampleOutput, crate::prepared::FoldError> {
        match self {
            Self::Legacy(state) => state.step_ref(sample),
            Self::MixedAir(state) | Self::Independent(state) => state.step_ref(sample),
        }
    }
    /// Read an owned repeatable snapshot; the final row holds no forward duration.
    pub fn finish(&self) -> RuleOutput {
        match self {
            Self::Legacy(s) => s.finish(),
            Self::MixedAir(s) => s.finish(),
            Self::Independent(s) => s.finish(),
        }
    }
    pub(crate) fn evaluate(self, inputs: &Inputs) -> Result<RuleOutput, String> {
        match self {
            Self::MixedAir(s) | Self::Independent(s) => s.evaluate(inputs),
            Self::Legacy(mut state) => {
                let columns = state.bind_columns(inputs)?;
                for (index, timestamp) in inputs.timestamps.iter().enumerate() {
                    state.step_column(&columns, *timestamp, index)?;
                }
                Ok(state.into_output())
            }
        }
    }
}
