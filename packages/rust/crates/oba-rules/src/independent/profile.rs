//! Static bindings for the explicitly supported handwritten rule slice.
use super::{
    HEATING_COMMAND, MINIMUM, MIXED, MODE, OUTDOOR, PROOF, RETURNED, STATE, SUPPLY,
    SUPPLY_SETPOINT, TOTAL,
};
#[derive(Clone, Copy)]
pub(super) enum RuleKind {
    MixedLow,
    MixedHigh,
    HeatingLow,
    OutdoorFraction,
    HeatingFull,
    FreeCoolingPair,
    OutdoorWarm,
    OutdoorPair,
    OutdoorCold,
    CoolingRelative,
}
impl RuleKind {
    pub(super) fn from_id(id: &str) -> Result<Self, String> {
        match id {
            "g36.mzvav.fc02" => Ok(Self::MixedLow),
            "g36.mzvav.fc03" => Ok(Self::MixedHigh),
            "g36.mzvav.fc05" => Ok(Self::HeatingLow),
            "g36.mzvav.fc06" => Ok(Self::OutdoorFraction),
            "g36.mzvav.fc07" => Ok(Self::HeatingFull),
            "g36.mzvav.fc08" => Ok(Self::FreeCoolingPair),
            "g36.mzvav.fc09" => Ok(Self::OutdoorWarm),
            "g36.mzvav.fc10" => Ok(Self::OutdoorPair),
            "g36.mzvav.fc11" => Ok(Self::OutdoorCold),
            "g36.mzvav.fc12" => Ok(Self::CoolingRelative),
            _ => Err(format!("Unsupported independent rule: {id}")),
        }
    }
    pub(super) fn required(self) -> &'static [&'static str] {
        match self {
            Self::MixedLow | Self::MixedHigh => &[MIXED, RETURNED, OUTDOOR, PROOF, MODE],
            Self::HeatingLow | Self::FreeCoolingPair | Self::CoolingRelative => {
                &[SUPPLY, MIXED, STATE, PROOF, MODE]
            }
            Self::OutdoorFraction => {
                &[MIXED, RETURNED, OUTDOOR, MINIMUM, TOTAL, STATE, PROOF, MODE]
            }
            Self::HeatingFull => &[SUPPLY, SUPPLY_SETPOINT, HEATING_COMMAND, STATE, PROOF, MODE],
            Self::OutdoorWarm | Self::OutdoorCold => {
                &[OUTDOOR, SUPPLY_SETPOINT, STATE, PROOF, MODE]
            }
            Self::OutdoorPair => &[MIXED, OUTDOOR, STATE, PROOF, MODE],
        }
    }
    pub(super) fn measurements(self) -> &'static [&'static str] {
        match self {
            Self::MixedLow | Self::MixedHigh => &[MIXED, RETURNED, OUTDOOR],
            Self::HeatingLow | Self::FreeCoolingPair | Self::CoolingRelative => &[SUPPLY, MIXED],
            Self::OutdoorFraction => &[RETURNED, OUTDOOR],
            Self::HeatingFull => &[SUPPLY],
            Self::OutdoorWarm | Self::OutdoorCold => &[OUTDOOR],
            Self::OutdoorPair => &[MIXED, OUTDOOR],
        }
    }
    pub(super) fn allowed_states(self) -> Option<&'static [u8]> {
        match self {
            Self::MixedLow | Self::MixedHigh => None,
            Self::HeatingLow | Self::HeatingFull => Some(&[1]),
            Self::OutdoorFraction => Some(&[1, 4]),
            Self::FreeCoolingPair | Self::OutdoorWarm => Some(&[2]),
            Self::OutdoorPair | Self::OutdoorCold => Some(&[3]),
            Self::CoolingRelative => Some(&[2, 3, 4]),
        }
    }
}
