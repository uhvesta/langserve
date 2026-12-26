// patterns/struct: braces in the pattern of `for`, and a `match` as the condition of `if`.
pub struct A { x: u8, y: Vec<u8>, z: bool }
pub fn sum(v: Vec<A>) -> usize {
    let mut n = 0;
    for A { x: _, y, z } in v { if z { n += y.len() } }
    n
}
pub fn guard(v: &[u8], t: Option<u8>) -> bool {
    if match v {
        [.., p, _] if t.is_some() => *p == 1,
        [.., last] if t.is_none() => *last == 2,
        _ => false,
    } { return true }
    false
}
