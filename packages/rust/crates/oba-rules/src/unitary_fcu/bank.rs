//! Original ordered bank arithmetic, split only to keep authored modules bounded.
#[derive(Default)]
pub(super) struct Bank {
    pub history: Vec<(f64, f64, f64)>,
}
impl Bank {
    pub fn mean(&self, t: f64, w: f64, current: Option<f64>) -> Option<f64> {
        let c = current?;
        if w == 0. {
            return Some(c);
        }
        let left = t - w;
        let mut parts = vec![];
        let mut covered = 0.;
        for &(a, b, v) in &self.history {
            let dt = b.min(t) - a.max(left);
            if dt > 0. {
                parts.push((dt, v));
                covered += dt
            }
        }
        if covered < w {
            return None;
        }
        let scale = parts.iter().fold(0.0_f64, |m, (_, v)| m.max(v.abs()));
        if scale == 0. {
            return Some(0.);
        }
        let mut sum = 0.;
        if scale <= (f64::MAX / 2.) / w {
            for (dt, v) in parts {
                sum += v * dt
            }
            Some(sum / w)
        } else {
            for (dt, v) in parts {
                sum += (v / scale) * (dt / w)
            }
            Some(sum.clamp(-1., 1.) * scale)
        }
    }
}
