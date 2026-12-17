//! Original CHW tuner order and literal production; no canonical conversion shortcut.
use super::{
    json::{self, Node},
    Error, Result,
};
use crate::openfdd_profile::{literals::Literal, numeric::Numeric};
pub(super) struct Parameters {
    pub minimum: f64,
    pub require: f64,
    pub startup: usize,
    pub confirmation: Numeric,
}
pub(super) fn prepare(root: &Node) -> Result<Parameters> {
    let poll = json::finite(
        json::required(root, "pollSeconds", "source_parameters", "/pollSeconds")?,
        "source_parameters",
        "/pollSeconds",
    )?;
    if poll < 1.0 {
        return Err(Error::new(
            "source_parameters",
            "/pollSeconds",
            "poll_seconds must be finite and >= 1",
        ));
    }
    let Node::Object(raw) = json::required(
        root,
        "sourceTunerOverrides",
        "source_parameters",
        "/sourceTunerOverrides",
    )?
    else {
        return Err(Error::new(
            "source_parameters",
            "/sourceTunerOverrides",
            "Expected ordered tuner object",
        ));
    };
    let mut overrides = raw.clone();
    if let Some(i) = overrides
        .iter()
        .position(|(key, _)| key == "require_operational_gate")
    {
        let (_, old) = overrides.remove(i);
        if !overrides.iter().any(|(key, _)| key == "require_run_proof") {
            overrides.push(("require_run_proof".into(), old));
        }
    }
    for retired in ["startup_delay_min", "minimum_active_coverage_pct"] {
        if overrides.iter().any(|(key, _)| key == retired) {
            return Err(Error::new(
                "source_parameters",
                "/sourceTunerOverrides",
                format!("CHW-1.{retired} was retired"),
            ));
        }
    }
    let (mut minimum, mut confirm, mut require) = (2.222222, 15.0, 1.0);
    for (key, value) in overrides {
        let (low, high) = match key.as_str() {
            "min_dt" => (0.555556, 6.666667),
            "confirm_min" => (0.0, 60.0),
            "require_run_proof" => (0.0, 1.0),
            _ => {
                return Err(Error::new(
                    "source_parameters",
                    "/sourceTunerOverrides",
                    format!("Unknown tuner {key} for CHW-1"),
                ))
            }
        };
        let path = format!("/sourceTunerOverrides/{key}");
        let number = json::finite(&value, "source_parameters", &path)?;
        if !(low..=high).contains(&number) {
            return Err(Error::new(
                "source_parameters",
                &path,
                "Tuner outside range",
            ));
        }
        match key.as_str() {
            "min_dt" => minimum = number,
            "confirm_min" => confirm = number,
            _ => require = number,
        }
    }
    let confirmation = Literal::from_f64(confirm * 60.0)
        .and_then(|v| v.numeric())
        .map_err(Error::invariant)?;
    Ok(Parameters {
        minimum,
        require,
        startup: (900.0 / poll).ceil().max(1.0) as usize,
        confirmation,
    })
}
