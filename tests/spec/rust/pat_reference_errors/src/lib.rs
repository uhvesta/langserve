// patterns: moving out through a reference pattern is an error; & must match a reference.
pub fn mv(v: &(u8, String)) {
    let &(a, b) = v; // ERROR cannot move out
}
pub fn no_ref(v: u8) {
    let &x = v; // ERROR mismatched types
}
