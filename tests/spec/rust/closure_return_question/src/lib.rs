// expressions/closure: return and ? inside a closure belong to the closure.
use std::num::ParseIntError;
pub fn go(v: &[&str]) -> usize {
    let parse = |s: &str| -> Result<u8, ParseIntError> {
        let n = s.parse()?;
//          ^ type: u8
        Ok(n)
    };
    let early = |x: u8| {
        if x == 0 {
            return "zero";
        }
        "more"
    };
    let e = early(1);
//      ^ type: &str
    v.iter().filter_map(|s| parse(s).ok()).count() + e.len()
}
