// items/use-declarations: a glob import brings only what may be named where it is written.
mod error {
    const CORRUPT: i32 = 1;
    const ONLY: i32 = CORRUPT;
    pub(super) const NEAR: i32 = ONLY;
    pub mod deep {
        pub(super) fn low() {}
        pub(in crate::error) struct Low;
    }
    pub fn go() {
        deep::low();
        let _ = deep::Low;
    }
}
mod bindings {
    pub const CORRUPT: &str = "x";
}
pub use bindings::*;
pub use error::*;
pub fn go() -> &'static str {
    let c = CORRUPT;
    //  ^ type: &str
    error::go();
    let _ = NEAR;
    c
}
pub fn bad() -> i32 {
    ONLY // ERROR a private constant is not imported
}
pub fn bad_path() {
    error::deep::low(); // ERROR private function
    let _ = error::deep::Low; // ERROR private struct
}
