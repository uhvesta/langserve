use serde_json::Value;
pub fn f(s: &str) -> Value { serde_json::from_str(s).unwrap() }
