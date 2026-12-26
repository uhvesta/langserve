// attributes/type_system, non_exhaustive: another crate needs a wildcard and cannot build the struct.
use lib::{E, S};
pub fn ok(e: E, s: S) -> u8 {
    let S { a, .. } = s;
    match e {
        E::A => a,
        _ => 0,
    }
}
pub fn bad_match(e: E) {
    match e { // ERROR non-exhaustive patterns
        E::A => {}
        E::B => {}
    }
}
pub fn bad_build() -> S {
    S { a: 1 } // ERROR cannot create non-exhaustive struct
}
