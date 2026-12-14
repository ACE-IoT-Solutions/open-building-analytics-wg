use std::collections::BTreeSet;

/// Explicit fan-proof source; no automatic fallback is performed.
#[derive(Clone, Copy)]
pub enum ProofSource {
    /// Any finite status scalar, compared with the configured threshold.
    Status,
    /// Percent command, requiring a value and threshold in 0–100.
    Command,
}
/// Explicit fan proof for the stage fold.
#[derive(Clone)]
pub struct FanProof {
    /// Input column name.
    pub role: String,
    /// Status or percent-command convention.
    pub source: ProofSource,
    /// Running means strictly above this threshold.
    pub threshold: f64,
}
/// One independent held-forward measurement window.
#[derive(Clone)]
pub struct WindowSpec {
    /// Input measurement role.
    pub role: String,
    /// Full trailing duration; zero means current value.
    pub seconds: f64,
    /// Output diagnostic series name.
    pub diagnostic: String,
}
/// Optional diagnostic-state applicability, independent of smoothing.
#[derive(Clone)]
pub struct StateGate {
    /// Preclassified state input role, domain integers 1–5.
    pub role: String,
    /// Nonempty unique subset of states 1–5.
    pub allowed: Vec<u8>,
}
/// Independent fan-start holdoff; missing predicate operands do not restart activation.
#[derive(Clone, Copy)]
pub struct Startup {
    /// Required proven-running duration.
    pub seconds: f64,
}
/// Suppression following the latest actual mode change across all served zone groups.
#[derive(Clone)]
pub struct ModeChange {
    /// UTC Unix-second aggregate input; future observations are missing evidence.
    pub last_changed_role: String,
    /// Suppression duration.
    pub seconds: f64,
}
/// Bounded commissioning override of mode suppression and confirmation only.
#[derive(Clone, Copy)]
pub struct TestMode {
    /// UTC Unix-second start; -1 disables the override.
    pub started_at: f64,
    /// Positive duration capped at two hours.
    pub duration_seconds: f64,
}
/// Typed settings for independent measurement, applicability and optional control stages.
#[derive(Clone)]
pub struct StageConfig {
    /// Optional fan-start holdoff.
    pub startup: Option<Startup>,
    /// Optional zone-group-mode suppression.
    pub mode_change: Option<ModeChange>,
    /// Optional bounded commissioning override.
    pub test_mode: Option<TestMode>,
    /// Selected fan proof.
    pub fan: FanProof,
    /// Independent measurement windows; each role and diagnostic must be unique.
    pub windows: Vec<WindowSpec>,
    /// Optional state gate; absence introduces no state-column requirement.
    pub gate: Option<StateGate>,
    /// Additional current predicate operands. Window roles are also current-required.
    pub current_required: Vec<String>,
    /// Maximum eligible forward interval; larger gaps reset measurement banks.
    pub max_gap_seconds: f64,
    /// Continuous true time required before confirmation.
    pub confirmation_seconds: f64,
    /// Minimum covered/active duration fraction.
    pub coverage_floor: f64,
}
/// Compiled names, indices and settings reused by batch and streaming evaluation.
#[derive(Clone)]
pub struct Plan {
    pub(super) config: StageConfig,
    pub(super) names: Vec<String>,
    pub(super) proof: usize,
    pub(super) gate: Option<(usize, u8)>,
    pub(super) windows: Vec<usize>,
    pub(super) required: Vec<usize>,
    pub(super) mode: Option<usize>,
}
impl Plan {
    /// Validate the typed configuration and bind all role names once.
    pub fn compile(config: StageConfig) -> Result<Self, String> {
        if config
            .startup
            .is_some_and(|s| !s.seconds.is_finite() || s.seconds < 0.)
            || config
                .mode_change
                .as_ref()
                .is_some_and(|m| !m.seconds.is_finite() || m.seconds < 0.)
            || config.test_mode.is_some_and(|t| {
                !t.started_at.is_finite()
                    || t.started_at < -1.
                    || !t.duration_seconds.is_finite()
                    || !(1. ..=7200.).contains(&t.duration_seconds)
            })
        {
            return Err("Invalid optional control settings".into());
        }
        if !config.fan.threshold.is_finite()
            || (matches!(config.fan.source, ProofSource::Command)
                && !(0. ..=100.).contains(&config.fan.threshold))
        {
            return Err("Invalid fan threshold".into());
        }
        if !config.max_gap_seconds.is_finite()
            || config.max_gap_seconds <= 0.
            || !config.confirmation_seconds.is_finite()
            || config.confirmation_seconds < 0.
            || !config.coverage_floor.is_finite()
            || !(0. ..=1.).contains(&config.coverage_floor)
        {
            return Err("Invalid stage duration or coverage setting".into());
        }
        let mut roles = BTreeSet::from([config.fan.role.clone()]);
        let mut required = BTreeSet::new();
        let mut windows = BTreeSet::new();
        let mut diagnostics = BTreeSet::new();
        for window in &config.windows {
            if (config.mode_change.is_some() && window.diagnostic == "modeSuppressed")
                || (config.test_mode.is_some() && window.diagnostic == "testModeActive")
            {
                return Err("Measurement diagnostic conflicts with enabled control".into());
            }
            if !window.seconds.is_finite()
                || window.seconds < 0.
                || !windows.insert(window.role.clone())
                || window.diagnostic.is_empty()
                || !diagnostics.insert(window.diagnostic.clone())
            {
                return Err("Invalid or duplicate measurement window".into());
            }
            required.insert(window.role.clone());
        }
        required.extend(config.current_required.iter().cloned());
        if let Some(mode) = &config.mode_change {
            required.insert(mode.last_changed_role.clone());
        }
        roles.extend(required.iter().cloned());
        let mut mask = 0u8;
        if let Some(gate) = &config.gate {
            if gate.allowed.is_empty() {
                return Err("Empty operating-state gate".into());
            }
            for state in &gate.allowed {
                if !(1..=5).contains(state) || mask & (1 << state) != 0 {
                    return Err("Invalid or duplicate allowed state".into());
                }
                mask |= 1 << state;
            }
            roles.insert(gate.role.clone());
        }
        if roles.contains("") {
            return Err("Empty role binding".into());
        }
        let names: Vec<_> = roles.into_iter().collect();
        let index = |role: &str| {
            names
                .binary_search_by(|name| name.as_str().cmp(role))
                .unwrap()
        };
        Ok(Self {
            proof: index(&config.fan.role),
            gate: config.gate.as_ref().map(|gate| (index(&gate.role), mask)),
            windows: config
                .windows
                .iter()
                .map(|window| index(&window.role))
                .collect(),
            required: required.iter().map(|role| index(role)).collect(),
            mode: config
                .mode_change
                .as_ref()
                .map(|mode| index(&mode.last_changed_role)),
            names,
            config,
        })
    }
    /// Indexed streaming input order; batch callers bind the same names to columns once.
    pub fn roles(&self) -> &[String] {
        &self.names
    }
    /// Resolve a handwritten predicate's role index once; unknown names are explicit errors.
    pub fn index(&self, role: &str) -> Result<usize, String> {
        self.names
            .binary_search_by(|name| name.as_str().cmp(role))
            .map_err(|_| format!("Unbound stage role: {role}"))
    }
}
