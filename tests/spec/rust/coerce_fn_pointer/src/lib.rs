// type-coercions: fn items and capture-free closures become fn pointers, capturing ones do not.
pub fn inc(x: u8) -> u8 {
    x + 1
}
pub fn apply(f: fn(u8) -> u8) -> u8 {
    f(1)
}
pub fn go() -> u8 {
    let p: fn(u8) -> u8 = inc;
//      ^ type: fn(u8) -> u8
    let table = [inc as fn(u8) -> u8, |x| x * 2];
    apply(inc) + apply(|x| x + 2) + table[1](p(0))
}
pub fn bad(k: u8) -> u8 {
    apply(|x| x + k) // ERROR mismatched types
}
