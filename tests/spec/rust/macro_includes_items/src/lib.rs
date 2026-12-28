// A macro that includes a file may bring any item.
macro_rules! include_proto {
    ($p:literal) => {
        include!(concat!("", $p));
    };
}
pub mod v1 {
    include_proto!("made.rs");
}
pub mod v2 {}
use v1::Thing;
use v2::Other; // ERROR nothing is in it
pub fn f() -> Thing {
    Thing
}
pub fn g(_: Other) {}
