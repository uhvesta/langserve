// types/inferred: the function's return type drives collect, into and parse.
use std::collections::BTreeSet;
use std::num::ParseIntError;
pub fn set(v: &[&str]) -> Result<BTreeSet<i32>, ParseIntError> {
    let out = v.iter().map(|s| s.parse()).collect();
//      ^ type: Result<BTreeSet<i32>, ParseIntError>
    out
}
pub fn pairs() -> (Vec<u8>, Vec<u8>) {
    let (a, b) = (0..9u8).partition(|x| x % 2 == 0);
//       ^ type: Vec<u8>
    (a, b)
}
pub fn wide(x: u8) -> u64 {
    let y = x.into();
//      ^ type: u64
    y
}
