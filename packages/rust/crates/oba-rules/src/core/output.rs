//! Collect each diagnostic series directly; construct named maps only at finalization.
use super::settings::Kind;
use crate::{RuleOutput, Summary, Timeline};
use std::collections::BTreeMap;
#[derive(Clone)]
pub(super) struct Buffers {
    pub raw: Vec<Option<bool>>,
    pub confirmed: Vec<Option<bool>>,
    pub timeline: Timeline,
    primary: Vec<Option<f64>>,
    instant: Option<Vec<Option<f64>>>,
    mode: Option<Vec<Option<f64>>>,
    test: Option<Vec<Option<f64>>>,
}
impl Buffers {
    pub fn new(kind: Kind) -> Self {
        Self {
            raw: vec![],
            confirmed: vec![],
            timeline: Timeline {
                timestamps: vec![],
                raw: vec![],
                confirmed: vec![],
            },
            primary: vec![],
            instant: matches!(kind, Kind::Pressure).then(Vec::new),
            mode: (!matches!(kind, Kind::Flatline)).then(Vec::new),
            test: (!matches!(kind, Kind::Flatline)).then(Vec::new),
        }
    }
    pub fn reserve(&mut self, count: usize) {
        self.raw.reserve(count);
        self.confirmed.reserve(count);
        self.primary.reserve(count);
        self.timeline.timestamps.reserve(count);
        self.timeline.raw.reserve(count);
        self.timeline.confirmed.reserve(count);
        for series in [&mut self.instant, &mut self.mode, &mut self.test]
            .into_iter()
            .flatten()
        {
            series.reserve(count);
        }
    }
    pub fn try_reserve_steps(
        &mut self,
        count: usize,
        timeline: usize,
    ) -> Result<(), std::collections::TryReserveError> {
        self.raw.try_reserve_exact(count)?;
        self.confirmed.try_reserve_exact(count)?;
        self.primary.try_reserve_exact(count)?;
        self.timeline.timestamps.try_reserve_exact(timeline)?;
        self.timeline.raw.try_reserve_exact(timeline)?;
        self.timeline.confirmed.try_reserve_exact(timeline)?;
        for series in [&mut self.instant, &mut self.mode, &mut self.test]
            .into_iter()
            .flatten()
        {
            series.try_reserve_exact(count)?;
        }
        Ok(())
    }
    pub fn record(
        &mut self,
        primary: Option<f64>,
        instant: Option<f64>,
        mode: Option<bool>,
        testing: bool,
    ) {
        self.primary.push(primary);
        if let Some(series) = &mut self.instant {
            series.push(instant);
        }
        if let Some(series) = &mut self.mode {
            series.push(mode.map(|value| if value { 1. } else { 0. }));
        }
        if let Some(series) = &mut self.test {
            series.push(Some(if testing { 1. } else { 0. }));
        }
    }
    pub fn output(self, kind: Kind, summary: Summary) -> RuleOutput {
        let mut diagnostics = BTreeMap::from([(kind.primary_name().into(), self.primary)]);
        for (name, series) in [
            ("rawInstant", self.instant),
            ("modeSuppressed", self.mode),
            ("testModeActive", self.test),
        ] {
            if let Some(series) = series {
                diagnostics.insert(name.into(), series);
            }
        }
        RuleOutput {
            profile_id: None,
            source_summary: None,
            source_execution: None,
            raw: self.raw,
            confirmed: self.confirmed,
            timeline: self.timeline,
            diagnostics,
            summary,
        }
    }
}
