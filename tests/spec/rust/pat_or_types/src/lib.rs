// patterns, or-patterns: a name has one type in all alternatives.
pub fn go(v: Result<u8, u16>) -> u8 {
    match v {
        Ok(x) | Err(x) => x, // ERROR mismatched types
    }
}
