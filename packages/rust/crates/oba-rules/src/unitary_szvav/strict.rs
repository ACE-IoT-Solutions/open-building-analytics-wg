//! Strict lexical JSON decoding; decoded object member duplication is rejected at every depth.
use serde_json::{Map, Value};
pub fn parse(raw: &str) -> Result<Value, ()> {
    let mut parser = Parser {
        raw,
        position: 0,
        depth: 0,
    };
    let value = parser.value()?;
    parser.space();
    if parser.position == raw.len() {
        Ok(value)
    } else {
        Err(())
    }
}
struct Parser<'a> {
    raw: &'a str,
    position: usize,
    depth: usize,
}
impl Parser<'_> {
    fn space(&mut self) {
        while self
            .raw
            .as_bytes()
            .get(self.position)
            .is_some_and(|b| matches!(b, b' ' | b'\t' | b'\r' | b'\n'))
        {
            self.position += 1;
        }
    }
    fn byte(&self) -> Option<u8> {
        self.raw.as_bytes().get(self.position).copied()
    }
    fn take(&mut self, byte: u8) -> Result<(), ()> {
        self.space();
        if self.byte() == Some(byte) {
            self.position += 1;
            Ok(())
        } else {
            Err(())
        }
    }
    fn string(&mut self) -> Result<String, ()> {
        self.space();
        let start = self.position;
        if self.byte() != Some(b'"') {
            return Err(());
        }
        self.position += 1;
        loop {
            match self.byte() {
                Some(b'"') => {
                    self.position += 1;
                    return serde_json::from_str(&self.raw[start..self.position]).map_err(|_| ());
                }
                Some(b'\\') => {
                    self.position += 1;
                    if self.byte().is_none() {
                        return Err(());
                    }
                    self.position += 1;
                }
                Some(0..=31) | None => return Err(()),
                Some(_) => self.position += 1,
            }
        }
    }
    fn value(&mut self) -> Result<Value, ()> {
        self.space();
        if self.depth >= 128 {
            return Err(());
        }
        self.depth += 1;
        let result = match self.byte() {
            Some(b'{') => self.object(),
            Some(b'[') => self.array(),
            Some(b'"') => self.string().map(Value::String),
            Some(b't') => self.literal("true", Value::Bool(true)),
            Some(b'f') => self.literal("false", Value::Bool(false)),
            Some(b'n') => self.literal("null", Value::Null),
            Some(b'-' | b'0'..=b'9') => self.number(),
            _ => Err(()),
        };
        self.depth -= 1;
        result
    }
    fn literal(&mut self, text: &str, value: Value) -> Result<Value, ()> {
        if self.raw[self.position..].starts_with(text) {
            self.position += text.len();
            Ok(value)
        } else {
            Err(())
        }
    }
    fn object(&mut self) -> Result<Value, ()> {
        self.take(b'{')?;
        self.space();
        let mut object = Map::new();
        if self.byte() == Some(b'}') {
            self.position += 1;
            return Ok(Value::Object(object));
        }
        loop {
            let key = self.string()?;
            if object.contains_key(&key) {
                return Err(());
            }
            self.take(b':')?;
            let value = self.value()?;
            object.insert(key, value);
            self.space();
            match self.byte() {
                Some(b'}') => {
                    self.position += 1;
                    break;
                }
                Some(b',') => self.position += 1,
                _ => return Err(()),
            }
        }
        Ok(Value::Object(object))
    }
    fn array(&mut self) -> Result<Value, ()> {
        self.take(b'[')?;
        self.space();
        let mut array = Vec::new();
        if self.byte() == Some(b']') {
            self.position += 1;
            return Ok(Value::Array(array));
        }
        loop {
            array.push(self.value()?);
            self.space();
            match self.byte() {
                Some(b']') => {
                    self.position += 1;
                    break;
                }
                Some(b',') => self.position += 1,
                _ => return Err(()),
            }
        }
        Ok(Value::Array(array))
    }
    fn digits(&mut self) -> usize {
        let start = self.position;
        while self.byte().is_some_and(|b| b.is_ascii_digit()) {
            self.position += 1;
        }
        self.position - start
    }
    fn number(&mut self) -> Result<Value, ()> {
        let start = self.position;
        if self.byte() == Some(b'-') {
            self.position += 1;
        }
        if self.byte() == Some(b'0') {
            self.position += 1;
        } else if self.digits() == 0 {
            return Err(());
        }
        if self.byte() == Some(b'.') {
            self.position += 1;
            if self.digits() == 0 {
                return Err(());
            }
        }
        if matches!(self.byte(), Some(b'e' | b'E')) {
            self.position += 1;
            if matches!(self.byte(), Some(b'+' | b'-')) {
                self.position += 1;
            }
            if self.digits() == 0 {
                return Err(());
            }
        }
        let value: Value = serde_json::from_str(&self.raw[start..self.position]).map_err(|_| ())?;
        if value.is_number() {
            Ok(value)
        } else {
            Err(())
        }
    }
}
/// Return direct members in lexical source order, retaining each member's raw value.
pub fn members(raw: &str) -> Result<Vec<(String, &str)>, ()> {
    let mut parser = Parser {
        raw,
        position: 0,
        depth: 0,
    };
    parser.take(b'{')?;
    parser.space();
    let mut members = Vec::new();
    if parser.byte() == Some(b'}') {
        return Ok(members);
    }
    loop {
        let key = parser.string()?;
        parser.take(b':')?;
        parser.space();
        let start = parser.position;
        parser.value()?;
        let end = parser.position;
        members.push((key, &raw[start..end]));
        parser.space();
        match parser.byte() {
            Some(b'}') => break,
            Some(b',') => parser.position += 1,
            _ => return Err(()),
        }
    }
    Ok(members)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn duplicate_decoded_keys_and_surrogates_refuse() {
        assert!(parse(r#"{"a":{"b":1,"\u0062":2}}"#).is_err());
        assert!(parse(r#""\ud800""#).is_err());
        assert!(parse("01").is_err());
        assert!(parse("[1,]").is_err());
        assert!(parse("1e9999").is_ok());
    }
    #[test]
    fn private_markers_remain_objects() {
        assert!(parse(r#"{"$serde_json::private::Number":"4"}"#)
            .unwrap()
            .is_object());
    }
}
