use crate::admission::{equal, extras, object, present, text, Channel};
use crate::{finite, refuse, Result};
use serde_json::Value;
pub(crate) struct Config {
    pub mu: f64,
    pub sigma: f64,
    pub kp: f64,
    pub km: f64,
    pub hp: f64,
    pub hm: f64,
}
pub(crate) fn config(v: &Value, c: Channel, hardware: &str) -> Result<Config> {
    let p = "/vpaccBinding";
    let b = v.as_object().unwrap();
    let code = "invalid_binding";
    if c == Channel::Reheat {
        let tp = format!("{p}/temperaturePair");
        let t = object(present(b, "temperaturePair", code, p)?, code, &tp)?;
        let kind = t
            .get("kind")
            .and_then(Value::as_str)
            .filter(|s| ["own-reheat-path", "qualified-serving-AHU-approximation"].contains(s))
            .ok_or_else(|| refuse(code, format!("{tp}/kind")))?;
        text(t, "description", code, &tp, true)?;
        let ahu = present(t, "servingAhuId", code, &tp)?;
        if !(ahu.is_null() || ahu.is_string())
            || (kind == "qualified-serving-AHU-approximation"
                && ahu.as_str().is_none_or(|s| s.trim().is_empty()))
        {
            return Err(refuse(code, format!("{tp}/servingAhuId")));
        }
        extras(t, &["kind", "description", "servingAhuId"], code, &tp)?;
    }
    let rp = format!("{p}/roles");
    let roles = object(&b["roles"], code, &rp)?;
    let inventory: Vec<_> = c.roles().iter().map(|r| r.0).collect();
    for k in &inventory {
        present(roles, k, code, &rp)?;
    }
    extras(roles, &inventory, code, &rp)?;
    for (role, column, unit) in c.roles() {
        let path = format!("{rp}/{role}");
        let r = object(&roles[*role], code, &path)?;
        equal(r, "unit", unit, code, &path)?;
        equal(r, "column", column, code, &path)?;
        extras(r, &["column", "unit"], code, &path)?;
    }
    let cp = format!("{p}/calibration");
    let code = "invalid_calibration";
    let m = object(&b["calibration"], code, &cp)?;
    let (error, quantity, unit) = match c {
        Channel::Flow => (
            "signed-flow-minus-active-target-v1",
            "volumeFlowRate",
            "m³/s",
        ),
        Channel::Zone => (
            "zone-cold-negative-6994-eq5c-v1",
            "temperatureDifference",
            "K",
        ),
        Channel::Reheat => (
            "closed-command-downstream-minus-upstream-v1",
            "temperatureDifference",
            "K",
        ),
    };
    for (key, expected) in [
        ("hardwareId", hardware),
        ("channel", c.id()),
        ("errorDefinition", error),
        ("quantity", quantity),
        ("unit", unit),
    ] {
        equal(m, key, expected, code, &cp)?;
    }
    if m.get("cadenceSeconds").and_then(finite) != Some(60.0) {
        return Err(refuse(code, format!("{cp}/cadenceSeconds")));
    }
    let mut nums = Vec::new();
    for k in ["mu", "sigma", "kPlus", "kMinus", "hPlus", "hMinus"] {
        let x = m
            .get(k)
            .and_then(finite)
            .ok_or_else(|| refuse(code, format!("{cp}/{k}")))?;
        if (matches!(k, "sigma" | "hPlus" | "hMinus") && x <= 0.0)
            || (matches!(k, "kPlus" | "kMinus") && x < 0.0)
        {
            return Err(refuse(code, format!("{cp}/{k}")));
        }
        nums.push(x);
    }
    let pp = format!("{cp}/provenance");
    let prov = object(present(m, "provenance", code, &cp)?, code, &pp)?;
    if !prov
        .get("kind")
        .and_then(Value::as_str)
        .is_some_and(|s| ["educational-hand-fixture", "commissioned"].contains(&s))
    {
        return Err(refuse(code, format!("{pp}/kind")));
    }
    text(prov, "trainingInterval", code, &pp, true)?;
    text(prov, "estimator", code, &pp, true)?;
    extras(prov, &["kind", "trainingInterval", "estimator"], code, &pp)?;
    extras(
        m,
        &[
            "hardwareId",
            "channel",
            "errorDefinition",
            "quantity",
            "unit",
            "cadenceSeconds",
            "mu",
            "sigma",
            "kPlus",
            "kMinus",
            "hPlus",
            "hMinus",
            "provenance",
        ],
        code,
        &cp,
    )?;
    Ok(Config {
        mu: nums[0],
        sigma: nums[1],
        kp: nums[2],
        km: nums[3],
        hp: nums[4],
        hm: nums[5],
    })
}
