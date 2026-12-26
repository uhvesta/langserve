// trait-bounds: a generic body may only use what its bounds give.
use std::fmt::Display;
pub fn ok<T: Display + PartialOrd>(a: T, b: T) -> String {
    if a < b {
        a.to_string()
    } else {
        format!("{b}")
    }
}
pub fn no_eq<T>(a: T, b: T) -> bool {
    a == b // ERROR binary operation cannot be applied
}
pub fn no_method<T>(a: T) {
    a.to_string(); // ERROR method cannot be called
}
pub fn no_bound<T>(a: T) -> String {
    ok(a, a) // ERROR T does not implement Display
}
