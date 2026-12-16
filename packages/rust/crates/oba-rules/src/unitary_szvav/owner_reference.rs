// Frozen04bee Value owner; test-only field visibility changed for representation parity.
//! Complete immutable native Value graph; bounded views never evaluate fault logic.
use serde::ser::{SerializeMap, SerializeSeq};
use serde::{Serialize, Serializer};
use serde_json::{json, Value};
use std::collections::BTreeSet;
const TRACE: [&str; 6] = [
    "timestampUtc",
    "state",
    "transitionCount",
    "rawReason",
    "operatorSuppression",
    "heldSeconds",
];
const TRUTH: [&str; 3] = ["raw", "unsuppressedConfirmed", "confirmed"];
/// All native rows and real control cuts, held until the caller releases this owner.
pub struct SzvavResultOwner {
    pub(super) value: Value,
}
/// Evaluate the unchanged complete profile before offering any presentation view.
pub fn evaluate_owned_result(id: &str, raw: &str) -> Result<SzvavResultOwner, Value> {
    super::ensure_available(id)?;
    let value = super::evaluate_candidate(id, raw);
    if value.get("error").is_some() {
        Err(value)
    } else {
        Ok(SzvavResultOwner { value })
    }
}
/// Presentation errors are separate from native scientific refusal envelopes.
pub fn view_error(path: &str, message: &str) -> Value {
    json!({"code":"worker_transport", "path":path, "message":message})
}
impl SzvavResultOwner {
    /// Serialize exactly the same full Value as the original raw API, on demand.
    pub fn export_json(&self) -> String {
        self.value.to_string()
    }
    /// Borrow metadata, summary and the first 200 records of both native sections.
    pub fn snapshot_json(&self) -> String {
        serde_json::to_string(&Snapshot(&self.value)).expect("native snapshot")
    }
    /// Bad reads leave this immutable owner usable; callers manage RPC invalidation.
    pub fn window_json(&self, section: &str, start: f64) -> Result<String, Value> {
        if section != "rows" && section != "segments" {
            return Err(view_error("/section", "Unknown native section."));
        }
        if !start.is_finite()
            || start.fract() != 0.
            || !(0. ..=9_007_199_254_740_991.).contains(&start)
        {
            return Err(view_error("/start", "Index must be a nonnegative integer."));
        }
        Ok(serde_json::to_string(&Page {
            value: &self.value,
            section,
            start,
        })
        .expect("native page"))
    }
}
struct Page<'a> {
    value: &'a Value,
    section: &'a str,
    start: f64,
}
impl Serialize for Page<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut map = serializer.serialize_map(Some(2))?;
        map.serialize_entry("start", &self.start)?;
        map.serialize_entry("rows", &Rows(self))?;
        map.end()
    }
}
struct Rows<'a, 'b>(&'a Page<'b>);
impl Serialize for Rows<'_, '_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let p = self.0;
        let key = if p.section == "rows" {
            "timestampUtc"
        } else {
            "segments"
        };
        let len = p.value["trace"][key]
            .as_array()
            .expect("native trace")
            .len();
        // Clamp separately before narrowing on wasm32; metadata retains caller index/-0.
        let start = p.start.min(len as f64) as usize;
        let end = start.saturating_add(200).min(len);
        let mut seq = serializer.serialize_seq(Some(end - start))?;
        for i in start..end {
            if p.section == "rows" {
                seq.serialize_element(&Row(p.value, i))?;
            } else {
                seq.serialize_element(&p.value["trace"]["segments"][i])?;
            }
        }
        seq.end()
    }
}
struct Row<'a>(&'a Value, usize);
impl Serialize for Row<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let t = &self.0["trace"];
        let r = &self.0["result"];
        let means = t["processedMeans"].as_object().expect("native means");
        let mut map = serializer.serialize_map(Some(9 + means.len()))?;
        for field in TRACE {
            map.serialize_entry(field, &t[field][self.1])?;
        }
        for field in TRUTH {
            map.serialize_entry(field, &r[field][self.1])?;
        }
        for (key, values) in means {
            map.serialize_entry(&format!("processedMeans.{key}"), &values[self.1])?;
        }
        map.end()
    }
}
struct Metadata<'a>(&'a Value);
impl Serialize for Metadata<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let mut map = serializer.serialize_map(Some(5))?;
        for field in ["transportId", "policyId", "ruleId", "equipmentId"] {
            map.serialize_entry(field, &self.0[field])?;
        }
        map.serialize_entry("result.policyId", &self.0["result"]["policyId"])?;
        map.end()
    }
}
struct Snapshot<'a>(&'a Value);
impl Serialize for Snapshot<'_> {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        let v = self.0;
        let t = &v["trace"];
        let mut fields: Vec<String> = TRACE.into_iter().chain(TRUTH).map(str::to_owned).collect();
        fields.extend(
            t["processedMeans"]
                .as_object()
                .expect("native means")
                .keys()
                .map(|key| format!("processedMeans.{key}")),
        );
        let segments = t["segments"].as_array().expect("native segments");
        let segment_fields: BTreeSet<&str> = segments
            .iter()
            .flat_map(|s| {
                s.as_object()
                    .expect("native segment")
                    .keys()
                    .map(String::as_str)
            })
            .collect();
        let mut map = serializer.serialize_map(Some(8))?;
        map.serialize_entry("metadata", &Metadata(v))?;
        map.serialize_entry("summary", &v["result"]["summary"])?;
        map.serialize_entry(
            "rowCount",
            &t["timestampUtc"].as_array().expect("native times").len(),
        )?;
        map.serialize_entry("segmentCount", &segments.len())?;
        map.serialize_entry("rowFields", &fields)?;
        map.serialize_entry("segmentFields", &segment_fields)?;
        map.serialize_entry(
            "rows",
            &Page {
                value: v,
                section: "rows",
                start: 0.,
            },
        )?;
        map.serialize_entry(
            "segments",
            &Page {
                value: v,
                section: "segments",
                start: 0.,
            },
        )?;
        map.end()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn bounded_complete_views_and_nonmutating_invalid_reads() {
        // Presentation-only graph, not a fault oracle or evaluated science fixture.
        let n = 401;
        let mut value = json!({"transportId":"t","policyId":"p","ruleId":"r","equipmentId":"e",
            "result":{"policyId":"p","summary":{"status":"unknown"}},"trace":{"processedMeans":{}}});
        for key in TRACE {
            value["trace"][key] = json!((0..n).collect::<Vec<_>>());
        }
        for key in TRUTH {
            value["result"][key] = json!(vec![false; n]);
        }
        value["trace"]["processedMeans"]["S"] =
            json!(vec![json!({"value":-0.0,"ready":true,"reason":null}); n]);
        value["trace"]["segments"] = json!((0..n)
            .map(|i| json!({"sourceRow":i,"event":"observation"}))
            .collect::<Vec<_>>());
        let owner = SzvavResultOwner { value };
        let original = owner.export_json();
        let snapshot: Value = serde_json::from_str(&owner.snapshot_json()).unwrap();
        assert_eq!(snapshot["rowCount"], n);
        assert_eq!(snapshot["rows"]["rows"].as_array().unwrap().len(), 200);
        assert_eq!(snapshot["segmentFields"], json!(["event", "sourceRow"]));
        for section in ["rows", "segments"] {
            let mut count = 0;
            for start in [0., 200., 400.] {
                let page: Value =
                    serde_json::from_str(&owner.window_json(section, start).unwrap()).unwrap();
                count += page["rows"].as_array().unwrap().len();
            }
            assert_eq!(count, n);
            for start in [-1., 0.5, f64::NAN, f64::INFINITY, 9_007_199_254_740_992.] {
                assert!(owner.window_json(section, start).is_err());
            }
            let page: Value =
                serde_json::from_str(&owner.window_json(section, 9_007_199_254_740_991.).unwrap())
                    .unwrap();
            assert_eq!(page["start"].as_f64().unwrap(), 9_007_199_254_740_991.);
            assert_eq!(page["rows"], json!([]));
            let page: Value =
                serde_json::from_str(&owner.window_json(section, -0.).unwrap()).unwrap();
            assert!(page["start"].as_f64().unwrap().is_sign_negative());
        }
        assert!(owner.window_json("other", 0.).is_err());
        assert_eq!(owner.export_json(), original);
    }
}
