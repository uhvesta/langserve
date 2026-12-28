// `use ::a::b` begins with a crate, also where a module has its name.
mod core {
    pub struct Own;
}
pub mod by_item {
    use super::core;
    use ::core::cmp::Ordering;
    pub fn f() -> (core::Own, Ordering) {
        (core::Own, Ordering::Less)
    }
}
pub fn in_body() -> core::Own {
    use ::core::cmp::Ordering::{self, *};
    let o: Ordering = Less;
    let _ = o;
    core::Own
}
pub fn missing() {
    use ::by_item::f; // ERROR no crate is called so
}
