//! Standard-block means; large finite windows use bounded source-segment delay storage.
use crate::graph::Graph;
use cdl_model::Value;
use serde_json::Value as Json;
pub fn large_role(case: &Json, role: &str, seconds: f64) -> bool {
    let bound = (f64::MAX / 2.) / seconds;
    seconds > 0.
        && case["frames"].as_array().is_some_and(|rs| {
            rs.iter()
                .any(|r| r["roles"][role].as_f64().is_some_and(|x| x.abs() > bound))
        })
}
pub fn ring_windows(case: &Json) -> Vec<f64> {
    let Some(windows) = case["card"]["pipeline"]["smoothing"]["windows"].as_array() else {
        return vec![];
    };
    windows
        .iter()
        .filter_map(|w| {
            let seconds = case["params"][w["secondsParameter"].as_str()?].as_f64()?;
            if seconds <= 0. {
                return None;
            }
            let role = w["role"].as_str()?;
            let bound = (f64::MAX / 2.) / seconds;
            case["frames"]
                .as_array()?
                .iter()
                .any(|r| r["roles"][role].as_f64().is_some_and(|x| x.abs() > bound))
                .then_some(seconds)
        })
        .collect()
}
fn safe_mean(g: &mut Graph, held: &str, param: &str, seconds: f64) -> (String, String) {
    let abs = g.unary("Reals.Abs", held, &[]);
    let bound = g.c((f64::MAX / 2.) / seconds);
    let safe = g.le(&abs, &bound);
    let zero = g.c(0.);
    let original = g.switch(held, &safe, &zero);
    let delta = [("delta", Value::Expr(format!("rule.{param}")))];
    let normal = g.unary("Reals.MovingAverage", &original, &delta);
    let unsafe_value = g.not(&safe);
    let flag = g.real(&unsafe_value);
    let fraction = g.unary("Reals.MovingAverage", &flag, &delta);
    let has_large = g.gt(&fraction, &zero);
    (normal, has_large)
}
pub fn mean(
    g: &mut Graph,
    held: &str,
    role: &str,
    param: &str,
    seconds: f64,
    period: f64,
    ring: bool,
) -> Result<String, String> {
    if !ring {
        return Ok(g.unary(
            "Reals.MovingAverage",
            held,
            &[("delta", Value::Expr(format!("rule.{param}")))],
        ));
    }
    let count = (seconds / period).round() as usize;
    if count == 0 || count > 256 {
        return Err(
            "unsupported_profile: large finite mean requires1..256 source storage slots".into(),
        );
    }
    let (normal, has_large) = safe_mean(g, held, param, seconds);
    let mut values = vec![];
    let mut origins = vec![];
    let mut value = role.to_owned();
    let mut origin = "measurement_segment_timestamp".to_owned();
    for _ in 0..count {
        value = g.delay(&value, period);
        origin = g.delay(&origin, period);
        values.push(value.clone());
        origins.push(origin.clone());
    }
    let abs_values = values
        .iter()
        .map(|v| g.unary("Reals.Abs", v, &[]))
        .collect::<Vec<_>>();
    let scale = abs_values[1..]
        .iter()
        .fold(abs_values[0].clone(), |a, b| g.bin("Reals.Max", &a, b));
    let zero = g.c(0.);
    let one = g.c(1.);
    let positive = g.gt(&scale, &zero);
    let denominator = g.switch(&scale, &positive, &one);
    let step = g.c(period);
    let window = g.parameter(param);
    let mut duration = step.clone();
    let mut terms = vec![];
    for i in 0..count {
        if i > 0 {
            let le = g.le(&origins[i], &origins[i - 1]);
            let ge = g.ge(&origins[i], &origins[i - 1]);
            let same = g.and(&le, &ge);
            let longer = g.bin("Reals.Add", &duration, &step);
            duration = g.switch(&longer, &same, &step);
        }
        let emit = if i + 1 == count {
            g.bc(true)
        } else {
            let le = g.le(&origins[i], &origins[i + 1]);
            let ge = g.ge(&origins[i], &origins[i + 1]);
            let same = g.and(&le, &ge);
            g.not(&same)
        };
        let normalized = g.bin("Reals.Divide", &values[i], &denominator);
        let weight = g.bin("Reals.Divide", &duration, &window);
        let term = g.bin("Reals.Multiply", &normalized, &weight);
        terms.push(g.switch(&term, &emit, &zero));
    }
    // Python's pinned binary64 sum uses a compensated accumulator. Each operation
    // below is an ordinary standard block; the host never sums window operands.
    let mut sum = zero.clone();
    let mut correction = zero;
    for term in terms.iter().rev() {
        let next = g.bin("Reals.Add", &sum, term);
        let abs_sum = g.unary("Reals.Abs", &sum, &[]);
        let abs_term = g.unary("Reals.Abs", term, &[]);
        let greater = g.ge(&abs_sum, &abs_term);
        let first = g.bin("Reals.Subtract", &sum, &next);
        let first = g.bin("Reals.Add", &first, term);
        let second = g.bin("Reals.Subtract", term, &next);
        let second = g.bin("Reals.Add", &second, &sum);
        let error = g.switch(&first, &greater, &second);
        correction = g.bin("Reals.Add", &correction, &error);
        sum = next;
    }
    let sum = g.bin("Reals.Add", &sum, &correction);
    let minus = g.c(-1.);
    let sum = g.bin("Reals.Max", &sum, &minus);
    let sum = g.bin("Reals.Min", &sum, &one);
    let fallback = g.bin("Reals.Multiply", &sum, &scale);
    Ok(g.switch(&fallback, &has_large, &normal))
}
