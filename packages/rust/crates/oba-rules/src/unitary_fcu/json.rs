use serde_json::{Map, Number, Value};
pub type NumericTokens = Vec<(String, usize, String)>;
#[cfg(test)]
pub fn parse(s: &str) -> Result<Value, ()> {
    parse_tokens(s).map(|x| x.0)
}
pub fn parse_tokens(s: &str) -> Result<(Value, NumericTokens), ()> {
    let mut p = Parser {
        s: s.as_bytes(),
        i: 0,
        tokens: vec![],
    };
    let v = p.value("")?;
    p.ws();
    if p.i == p.s.len() {
        Ok((v, p.tokens))
    } else {
        Err(())
    }
}
struct Parser<'a> {
    s: &'a [u8],
    i: usize,
    tokens: NumericTokens,
}
impl Parser<'_> {
    fn ws(&mut self) {
        while self.i < self.s.len() && b" \t\r\n".contains(&self.s[self.i]) {
            self.i += 1;
        }
    }
    fn string(&mut self) -> Result<String, ()> {
        let start = self.i;
        self.i += 1;
        while self.i < self.s.len() {
            match self.s[self.i] {
                b'"' => {
                    self.i += 1;
                    return serde_json::from_slice(&self.s[start..self.i]).map_err(|_| ());
                }
                b'\\' => self.i += 2,
                _ => self.i += 1,
            }
        }
        Err(())
    }
    fn value(&mut self, path: &str) -> Result<Value, ()> {
        self.ws();
        let c = *self.s.get(self.i).ok_or(())?;
        match c {
            b'"' => Ok(Value::String(self.string()?)),
            b'{' => {
                self.i += 1;
                self.ws();
                let mut m = Map::new();
                if self.s.get(self.i) == Some(&b'}') {
                    self.i += 1;
                    return Ok(Value::Object(m));
                }
                loop {
                    self.ws();
                    if self.s.get(self.i) != Some(&b'"') {
                        return Err(());
                    }
                    let k = self.string()?;
                    self.ws();
                    if self.s.get(self.i) != Some(&b':') {
                        return Err(());
                    }
                    self.i += 1;
                    let v = self.value(&format!("{path}/{}", ptr(&k)))?;
                    if m.insert(k, v).is_some() {
                        return Err(());
                    }
                    self.ws();
                    match self.s.get(self.i) {
                        Some(b'}') => {
                            self.i += 1;
                            break;
                        }
                        Some(b',') => self.i += 1,
                        _ => return Err(()),
                    }
                }
                Ok(Value::Object(m))
            }
            b'[' => {
                self.i += 1;
                self.ws();
                let mut a = vec![];
                if self.s.get(self.i) == Some(&b']') {
                    self.i += 1;
                    return Ok(Value::Array(a));
                }
                loop {
                    a.push(self.value(&format!("{path}/{}", a.len()))?);
                    self.ws();
                    match self.s.get(self.i) {
                        Some(b']') => {
                            self.i += 1;
                            break;
                        }
                        Some(b',') => self.i += 1,
                        _ => return Err(()),
                    }
                }
                Ok(Value::Array(a))
            }
            b'n' | b't' | b'f' => {
                let (token, v) = match c {
                    b'n' => ("null", Value::Null),
                    b't' => ("true", Value::Bool(true)),
                    _ => ("false", Value::Bool(false)),
                };
                if self.s.get(self.i..self.i + token.len()) != Some(token.as_bytes()) {
                    return Err(());
                }
                self.i += token.len();
                Ok(v)
            }
            b'-' | b'0'..=b'9' => {
                let st = self.i;
                if c == b'-' {
                    self.i += 1
                }
                match self.s.get(self.i) {
                    Some(b'0') => self.i += 1,
                    Some(b'1'..=b'9') => {
                        while self.s.get(self.i).is_some_and(u8::is_ascii_digit) {
                            self.i += 1
                        }
                    }
                    _ => return Err(()),
                }
                if self.s.get(self.i) == Some(&b'.') {
                    self.i += 1;
                    let a = self.i;
                    while self.s.get(self.i).is_some_and(u8::is_ascii_digit) {
                        self.i += 1
                    }
                    if a == self.i {
                        return Err(());
                    }
                }
                if matches!(self.s.get(self.i), Some(b'e' | b'E')) {
                    self.i += 1;
                    if matches!(self.s.get(self.i), Some(b'+' | b'-')) {
                        self.i += 1
                    }
                    let a = self.i;
                    while self.s.get(self.i).is_some_and(u8::is_ascii_digit) {
                        self.i += 1
                    }
                    if a == self.i {
                        return Err(());
                    }
                }
                self.tokens.push((
                    path.to_string(),
                    st,
                    std::str::from_utf8(&self.s[st..self.i])
                        .map_err(|_| ())?
                        .to_string(),
                ));
                let n = std::str::from_utf8(&self.s[st..self.i])
                    .map_err(|_| ())?
                    .parse::<f64>()
                    .map_err(|_| ())?;
                Ok(Number::from_f64(n)
                    .map(Value::Number)
                    .unwrap_or_else(|| Value::Object(Map::new())))
            }
            _ => Err(()),
        }
    }
}
pub fn ptr(s: &str) -> String {
    s.replace('~', "~0").replace('/', "~1")
}
pub fn schema(v: &Value, s: &Value, p: &str, tokens: &NumericTokens) -> Result<(), String> {
    if !v.is_number() {
        let binding_path = format!("/unitaryBinding{p}");
        if tokens.iter().any(|(path, _, _)| path == &binding_path) {
            return Err(p.into());
        }
    }
    if let Some(a) = s["oneOf"].as_array() {
        if a.iter().any(|x| schema(v, x, p, tokens).is_ok()) {
            return Ok(());
        }
        return Err(p.into());
    }
    if let Some(c) = s.get("const") {
        if !equal(v, c) {
            return Err(p.into());
        }
    }
    if let Some(a) = s["enum"].as_array() {
        if !a.iter().any(|x| equal(x, v)) {
            return Err(p.into());
        }
    }
    if let Some(t) = s["type"].as_str() {
        let ok = match t {
            "object" => v.is_object(),
            "array" => v.is_array(),
            "boolean" => v.is_boolean(),
            "number" => v.is_number(),
            "string" => v.is_string(),
            "null" => v.is_null(),
            _ => true,
        };
        if !ok {
            return Err(p.into());
        }
    }
    if let Some(x) = v.as_str() {
        if x.chars().count() < (s["minLength"].as_u64().unwrap_or(0) as usize) {
            return Err(p.into());
        }
    }
    if let Some(x) = v.as_f64() {
        if s["minimum"].as_f64().is_some_and(|m| x < m)
            || s["maximum"].as_f64().is_some_and(|m| x > m)
            || s["exclusiveMinimum"].as_f64().is_some_and(|m| x <= m)
        {
            return Err(p.into());
        }
    }
    if let Some(o) = v.as_object() {
        if let Some(props) = s["properties"].as_object() {
            for (k, ss) in super::schema_order::properties(s) {
                if let Some(x) = o.get(k) {
                    schema(x, ss, &format!("{p}/{}", ptr(k)), tokens)?
                } else if s["required"]
                    .as_array()
                    .is_some_and(|a| a.contains(&Value::String(k.clone())))
                {
                    return Err(format!("{p}/{}", ptr(k)));
                }
            }
            if s["additionalProperties"] == false {
                let mut keys: Vec<_> = o.keys().filter(|k| !props.contains_key(*k)).collect();
                keys.sort();
                if let Some(k) = keys.first() {
                    return Err(format!("{p}/{}", ptr(k)));
                }
            }
        }
    }
    if let Some(a) = v.as_array() {
        if a.len() < s["minItems"].as_u64().unwrap_or(0) as usize {
            return Err(p.into());
        }
        for (i, x) in a.iter().enumerate() {
            schema(x, &s["items"], &format!("{p}/{i}"), tokens)?;
            if s["uniqueItems"] == true && a[..i].contains(x) {
                return Err(format!("{p}/{i}"));
            }
        }
    }
    if let Some(a) = s["allOf"].as_array() {
        for ss in a {
            if ss.get("if").is_some() && schema(v, &ss["if"], p, tokens).is_ok() {
                schema(v, &ss["then"], p, tokens)?
            }
        }
    }
    Ok(())
}

fn equal(a: &Value, b: &Value) -> bool {
    match (a, b) {
        (Value::Number(x), Value::Number(y)) => x.as_f64() == y.as_f64(),
        (Value::Array(x), Value::Array(y)) => {
            x.len() == y.len() && x.iter().zip(y).all(|(a, b)| equal(a, b))
        }
        _ => a == b,
    }
}
