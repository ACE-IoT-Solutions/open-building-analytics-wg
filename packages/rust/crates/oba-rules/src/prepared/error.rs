use std::fmt;

/// Nonallocating refusals from the caller-provisioned native edge API.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PreparedStepError {
    /// The observation clock is not finite.
    NonFiniteTimestamp,
    /// The clock does not follow the last accepted observation.
    NonIncreasingTimestamp,
    /// The explicitly provisioned physical observation budget is exhausted.
    CapacityExceeded,
    /// An internal fold invariant failed; this is not a scientific assessment.
    InvariantViolation,
}
impl fmt::Display for PreparedStepError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Self::NonFiniteTimestamp => "Timestamps must be finite",
            Self::NonIncreasingTimestamp => "Timestamps must strictly increase",
            Self::CapacityExceeded => "Prepared observation capacity exhausted",
            Self::InvariantViolation => "Prepared streaming invariant failed",
        })
    }
}
impl std::error::Error for PreparedStepError {}

/// Preserve the exact owning/legacy adapter strings outside the prepared hotpath.
#[derive(Clone, Copy, Debug)]
pub(crate) enum FoldError {
    NonFinite,
    NonIncreasing,
    StageWidth,
    StageTime,
}
impl FoldError {
    pub(crate) fn message(self) -> &'static str {
        match self {
            Self::NonFinite => "Nonfinite timestamp",
            Self::NonIncreasing => "Timestamps must strictly increase",
            Self::StageWidth => "Unequal stage row width",
            Self::StageTime => "Stage timestamps must be finite and strictly increasing",
        }
    }
}
