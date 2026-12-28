// operators: the left side of `==` is known before the right one, so `Some(&s)` is adjusted to an `Option<&str>`.
pub enum Value {
    S(String),
}
impl Value {
    pub fn as_str(&self) -> Option<&str> {
        match self {
            Value::S(s) => Some(s),
        }
    }
}
pub fn go(v: Option<&Value>, id: &String, ids: &[&str], bytes: &[u8]) -> bool {
    let a = v.and_then(Value::as_str) == Some(id);
    let b = v.and_then(Value::as_str) == Some(&format!("a-{id}"));
    let c = ids.iter().any(|id| v.and_then(Value::as_str) == Some(id));
    let d = bytes.get(8..12) == Some(b"WEBP");
    a && b && c && d
}
pub fn bad(v: Option<&Value>, n: &u8) -> bool {
    v.and_then(Value::as_str) == Some(n) // ERROR mismatched types
}
