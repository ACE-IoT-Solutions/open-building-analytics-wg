use crate::aircx::native::{boundary::Run, engine::Sample, numeric};
use serde_json::{json, Value};
pub fn bounds(rows: &[Sample]) -> Value {
    if rows.is_empty() {
        return Value::Null;
    }
    json!({"firstSampleMicros":rows[0].tick.to_string(),"lastSampleMicros":rows.last().unwrap().tick.to_string(),"sampleCount":rows.len(),"spanMicroseconds":(rows.last().unwrap().tick-rows[0].tick).to_string()})
}
pub fn pending(id: &str, rows: &[Sample], reason: &str) -> Value {
    json!({"collectorId":id,"kind":"window","bounds":bounds(rows),"reason":reason,"calendar":null,"qualityIssues":[]})
}
pub fn record(id: &str, rows: &[Sample], now: i64) -> Value {
    json!({"collectorId":id,"kind":"window","bounds":bounds(rows),"emittedAtMicros":now.to_string(),"status":"pass","reason":null,"calendar":null,"metrics":{},"components":[],"companions":[],"hourlyObservations":[]})
}
pub fn component(id: &str, value: Option<bool>, reason: &str, skip: bool) -> Value {
    json!({"id":id,"state":match value {Some(true)=>"known_true",Some(false)=>"known_false",None if skip=>"not_evaluated",None=>"unavailable"},"reason":if value.is_some(){Value::Null}else{json!(reason)}})
}
pub struct Leaf {
    pub record: Value,
    pub arithmetic: bool,
}
impl Leaf {
    pub fn new(run: &Run, rows: &[Sample], now: i64) -> Self {
        Self {
            record: record(run.collector(), rows, now),
            arithmetic: false,
        }
    }
    pub fn metric(&mut self, id: &str, unit: &str, value: Option<f64>) -> Option<f64> {
        self.record["metrics"][id] = match value {
            Some(v) => numeric::available(v, unit),
            None => {
                self.arithmetic = true;
                numeric::absent(unit, "arithmetic_unavailable", false)
            }
        };
        value
    }
    pub fn test(&mut self, id: &str, value: Option<bool>) -> Option<bool> {
        if value.is_none() {
            self.arithmetic = true;
        }
        self.record["components"]
            .as_array_mut()
            .unwrap()
            .push(component(id, value, "arithmetic_unavailable", false));
        value
    }
    pub fn skip(&mut self, id: &str, metric: &str, unit: &str) {
        self.record["metrics"][metric] = numeric::absent(unit, "short_circuit", true);
        self.record["components"]
            .as_array_mut()
            .unwrap()
            .push(component(id, None, "short_circuit", true));
    }
    pub fn finish(&mut self, fault: Option<bool>) {
        match fault {
            Some(f) => {
                self.record["status"] = json!(if f { "fault" } else { "pass" });
                self.record["reason"] = Value::Null;
            }
            None => {
                self.record["status"] = json!("not_assessed");
                self.record["reason"] = json!("arithmetic_unavailable");
            }
        }
    }
}
pub fn terminal(run: &Run, rows: &[Sample], now: i64, reason: &str) -> Value {
    let mut r = record(run.collector(), rows, now);
    r["status"] = json!("not_assessed");
    r["reason"] = json!(reason);
    for (k, u) in run.spec["sourceUnitMetrics"].as_object().unwrap() {
        r["metrics"][k] = numeric::absent(u.as_str().unwrap(), reason, true);
    }
    for id in run.spec["namedComponentOrder"].as_array().unwrap() {
        r["components"].as_array_mut().unwrap().push(component(
            id.as_str().unwrap(),
            None,
            reason,
            true,
        ));
    }
    for id in run.spec["companionOrder"].as_array().unwrap() {
        r["companions"]
            .as_array_mut()
            .unwrap()
            .push(json!({"id":id,"state":"not_evaluated","reason":reason,"metrics":{}}));
    }
    r
}
pub fn abort(out: &mut Vec<Value>, id: &str, rows: &mut Vec<Sample>, now: i64, reason: &str) {
    if !rows.is_empty() {
        out.push(json!({"collectorId":id,"bounds":bounds(rows),"interruptedAtMicros":now.to_string(),"reason":reason}));
        rows.clear();
    }
}
