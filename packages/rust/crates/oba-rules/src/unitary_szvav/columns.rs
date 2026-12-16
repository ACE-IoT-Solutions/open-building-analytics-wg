//! Request-owned admitted arrays with one-time role resolution, without cell conversion.
use serde_json::Value;
use std::collections::BTreeMap;

pub(super) struct Columns {
    arrays: Vec<Vec<Value>>,
    // A missing role has no entry; a bound but missing column has an explicit None.
    roles: BTreeMap<String, Option<usize>>,
}
impl Columns {
    pub(super) fn new(columns: Value, roles: &BTreeMap<String, String>) -> Self {
        let Value::Object(columns) = columns else {
            unreachable!("columns object already admitted");
        };
        let mut arrays = Vec::with_capacity(columns.len());
        let mut indices = BTreeMap::new();
        for (name, value) in columns {
            let Value::Array(values) = value else {
                unreachable!("column arrays already admitted");
            };
            indices.insert(name, arrays.len());
            arrays.push(values);
        }
        let roles = roles
            .iter()
            .map(|(role, column)| (role.clone(), indices.get(column).copied()))
            .collect();
        Self { arrays, roles }
    }
    pub(super) fn cell(&self, role: &str, row: usize) -> &Value {
        self.roles
            .get(role)
            .and_then(|index| *index)
            .and_then(|index| self.arrays[index].get(row))
            .unwrap_or(&Value::Null)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn moved_cells_preserve_kinds_aliases_missing_and_special_names() {
        let mut source = json!({"columns": {
            "__proto__": [-0.0, null, false, "2", 2, 2.0], "constructor": [7]
        }});
        let before = source["columns"].clone();
        let roles = BTreeMap::from([
            ("first".into(), "__proto__".into()),
            ("alias".into(), "__proto__".into()),
            ("special".into(), "constructor".into()),
            ("missing".into(), "absent".into()),
        ]);
        let columns = Columns::new(source["columns"].take(), &roles);
        assert!(source["columns"].is_null());
        assert!(!columns.roles.contains_key("unbound"));
        assert_eq!(columns.roles["missing"], None);
        assert_eq!(columns.roles["first"], columns.roles["alias"]);
        for row in 0..8 {
            assert_eq!(columns.cell("first", row), &before["__proto__"][row]);
            assert_eq!(columns.cell("alias", row), &before["__proto__"][row]);
        }
        assert_eq!(
            columns.cell("first", 0).as_f64().unwrap().to_bits(),
            (-0.0f64).to_bits()
        );
        assert!(columns.cell("first", 4).as_number().unwrap().is_i64());
        assert!(columns.cell("first", 5).as_number().unwrap().is_f64());
        assert_eq!(columns.cell("special", 0), &json!(7));
        assert!(columns.cell("missing", 0).is_null());
        assert!(columns.cell("unbound", 0).is_null());
    }
}
