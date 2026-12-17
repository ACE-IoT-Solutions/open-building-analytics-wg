use crate::aircx::native::{boundary::escape, clock};
use serde_json::Value;
use std::collections::BTreeSet;
pub fn check_schema(v: &Value, s: &Value, root: &Value, path: &str, issues: &mut Vec<String>) {
    if let Some(r) = s["$ref"].as_str() {
        if let Some(s) = root.pointer(r.trim_start_matches('#')) {
            check_schema(v, s, root, path, issues);
        }
        return;
    }
    if let Some(a) = s["oneOf"].as_array() {
        if let Some(branch) = selected_kind_branch(v, a, root) {
            check_schema(v, branch, root, path, issues);
        } else {
            let all: Vec<Vec<String>> = a
                .iter()
                .map(|s| {
                    let mut i = vec![];
                    check_schema(v, s, root, path, &mut i);
                    i
                })
                .collect();
            if all.iter().filter(|x| x.is_empty()).count() != 1 {
                if let Some(best) = all.into_iter().min_by_key(|x| x.len()) {
                    issues.extend(best);
                } else {
                    issues.push(path.to_owned());
                }
            }
        }
    }
    if s.get("const").is_some_and(|x| x != v) {
        issues.push(path.to_owned());
    }
    if s["enum"].as_array().is_some_and(|a| !a.contains(v)) {
        issues.push(path.to_owned());
    }
    if let Some(t) = s["type"].as_str() {
        let ok = match t {
            "object" => v.is_object(),
            "array" => v.is_array(),
            "string" => v.is_string(),
            "number" => v.as_f64().is_some(),
            "integer" => v
                .as_f64()
                .is_some_and(|x| x.is_finite() && x.fract() == 0.0),
            "null" => v.is_null(),
            _ => true,
        };
        if !ok {
            issues.push(path.to_owned());
            return;
        }
    }
    if v.as_str().is_some_and(|x| {
        s["minLength"]
            .as_u64()
            .is_some_and(|n| x.len() < n as usize)
    }) {
        issues.push(path.to_owned());
    }
    if let Some(n) = v.as_f64() {
        for (key, ok) in [
            ("minimum", s["minimum"].as_f64().map(|x| n >= x)),
            ("maximum", s["maximum"].as_f64().map(|x| n <= x)),
            (
                "exclusiveMinimum",
                s["exclusiveMinimum"].as_f64().map(|x| n > x),
            ),
        ] {
            let _ = key;
            if ok == Some(false) {
                issues.push(path.to_owned());
            }
        }
    }
    if let Some(o) = v.as_object() {
        if let Some(req) = s["required"].as_array() {
            for k in req {
                let k = k.as_str().unwrap();
                if !o.contains_key(k) {
                    issues.push(format!("{path}/{}", escape(k)));
                }
            }
        }
        for (k, x) in o {
            let p = format!("{path}/{}", escape(k));
            if let Some(ss) = s["properties"].get(k) {
                check_schema(x, ss, root, &p, issues);
            } else if s["additionalProperties"] == false {
                issues.push(p);
            } else if s["additionalProperties"].is_object() {
                check_schema(x, &s["additionalProperties"], root, &p, issues);
            }
        }
    }
    if let Some(a) = v.as_array() {
        if s["minItems"].as_u64().is_some_and(|n| a.len() < n as usize) {
            issues.push(path.to_owned());
        }
        for (i, x) in a.iter().enumerate() {
            let p = format!("{path}/{i}");
            if s["uniqueItems"] == true && a[..i].contains(x) {
                issues.push(p.clone());
            }
            if s.get("items").is_some() {
                check_schema(x, &s["items"], root, &p, issues);
            }
        }
    }
    if let Some(a) = s["allOf"].as_array() {
        for ss in a {
            if let Some(cond) = ss.get("if") {
                let mut i = vec![];
                check_schema(v, cond, root, path, &mut i);
                if i.is_empty() {
                    check_schema(v, &ss["then"], root, path, issues);
                }
            } else {
                check_schema(v, ss, root, path, issues);
            }
        }
    }
}
// Select only a proven, disjoint string discriminator. All other schemas retain
// the generic oneOf diagnostic policy, including unknown or malformed selectors.
fn selected_kind_branch<'a>(
    value: &Value,
    branches: &'a [Value],
    root: &'a Value,
) -> Option<&'a Value> {
    let kind = value.get("kind")?.as_str()?;
    let mut kinds = BTreeSet::new();
    let mut selected = None;
    for branch in branches {
        let mut schema = branch;
        let mut refs = BTreeSet::new();
        while let Some(reference) = schema.get("$ref") {
            let reference = reference.as_str()?;
            let pointer = reference.strip_prefix('#')?;
            if !refs.insert(reference) {
                return None;
            }
            schema = root.pointer(pointer)?;
        }
        let expected = schema
            .get("properties")?
            .get("kind")?
            .get("const")?
            .as_str()?;
        if !kinds.insert(expected) {
            return None;
        }
        if expected == kind {
            selected = Some(branch);
        }
    }
    selected
}

#[cfg(test)]
#[path = "shape_tests.rs"]
mod tests;

pub fn schedule(b: &Value, issues: &mut Vec<String>) {
    let Some(s) = b.get("schedule") else { return };
    for field in ["weekly", "dateExceptions"] {
        if let Some(o) = s[field].as_object() {
            for (k, a) in o {
                let p = format!("/binding/schedule/{field}/{}", escape(k));
                if field == "dateExceptions" && clock::date(k).is_none() {
                    issues.push(p.clone());
                }
                let mut end = 0;
                let mut seen = BTreeSet::new();
                if let Some(a) = a.as_array() {
                    for (i, x) in a.iter().enumerate() {
                        let start = x["startMinute"].as_f64().map(|v| v as u64).unwrap_or(9999);
                        let stop = x["endMinute"].as_f64().map(|v| v as u64).unwrap_or(9999);
                        if !seen.insert((start, stop))
                            || (!(start == 0 && stop == 0) && (start >= stop || start < end))
                        {
                            issues.push(format!("{p}/{i}"));
                        }
                        if start != 0 || stop != 0 {
                            end = stop;
                        }
                    }
                }
            }
        }
    }
}
