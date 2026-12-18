use std::collections::VecDeque;
#[derive(Clone, Copy)]
struct Point {
    timestamp: f64,
    value: Option<f64>,
}
pub(super) struct Window {
    seconds: f64,
    points: VecDeque<Point>,
}
impl Window {
    pub fn new(seconds: f64) -> Self {
        Self {
            seconds,
            points: VecDeque::new(),
        }
    }
    pub fn try_reserve_steps(
        &mut self,
        count: usize,
    ) -> Result<(), std::collections::TryReserveError> {
        self.points.try_reserve_exact(count)
    }
    pub fn clear(&mut self) {
        self.points.clear();
    }
    pub fn observe(&mut self, timestamp: f64, value: Option<f64>) -> Option<f64> {
        if self.seconds == 0. {
            return value;
        }
        self.points.push_back(Point { timestamp, value });
        let start = timestamp - self.seconds;
        // Retain one boundary anchor; holes are retained just like numerical measurements.
        while self
            .points
            .get(1)
            .is_some_and(|point| point.timestamp <= start)
        {
            self.points.pop_front();
        }
        if self.points.front()?.timestamp > start {
            return None;
        }
        let mut scale = 0f64;
        for index in 1..self.points.len() {
            let previous = self.points[index - 1];
            let overlap = self.points[index].timestamp - previous.timestamp.max(start);
            if overlap > 0. {
                scale = scale.max(previous.value?.abs());
            }
        }
        if scale == 0. {
            return Some(0.);
        }
        // Keep established rounding when the absolute integral has ample headroom.
        // Large windows use a bounded convex sum instead of overflowing value*time.
        let integral_safe = scale <= (f64::MAX / 2.) / self.seconds;
        let mut total = 0.;
        for index in 1..self.points.len() {
            let previous = self.points[index - 1];
            let overlap = self.points[index].timestamp - previous.timestamp.max(start);
            if overlap > 0. {
                let value = previous.value?;
                total += if integral_safe {
                    value * overlap
                } else {
                    (value / scale) * (overlap / self.seconds)
                };
            }
        }
        let mean = if integral_safe {
            total / self.seconds
        } else {
            scale * total.clamp(-1., 1.)
        };
        mean.is_finite().then_some(mean)
    }
}
