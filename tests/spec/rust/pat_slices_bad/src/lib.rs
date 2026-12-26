// patterns: an array pattern must fit the length, and a slice pattern is refutable.
pub fn a(v: [u8; 2]) {
    let [x, y, z] = v; // ERROR pattern requires 3 elements
}
pub fn b(v: &[u8]) {
    let [x, y] = v; // ERROR refutable pattern
}
pub fn c(v: &[u8]) -> u8 {
    match v { // ERROR non-exhaustive patterns
        [] => 0,
        [_] => 1,
        [.., 0, _] => 2,
    }
}
pub fn d(v: &[bool]) -> u8 {
    match v {
        [] => 0,
        [true, ..] => 1,
        [.., false] => 2,
        [false, .., true] => 3,
    }
}
