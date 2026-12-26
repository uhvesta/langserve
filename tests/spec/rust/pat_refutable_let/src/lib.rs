// patterns, refutability: let, parameters and for loops need irrefutable patterns.
pub fn a(o: Option<u8>) {
    let Some(x) = o; // ERROR refutable pattern
}
pub fn b((x, 1): (u8, u8)) {} // ERROR refutable pattern
pub fn c(v: &[Option<u8>]) {
    for Some(x) in v {} // ERROR refutable pattern
}
