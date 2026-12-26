// patterns, or-patterns: a name missing from one alternative is an error.
pub fn a(v: (u8, u8)) -> u8 {
    match v {
        (x, 0) | (0, y) => 1, // ERROR variable is not bound in all patterns
        _ => 0,
    }
}
pub fn b(v: (u8, u8)) {
    let (z, z) = v; // ERROR identifier bound more than once
}
