// items/use-declarations: modules that glob each other resolve each name once.
pub mod a {
    pub use crate::b::*;
    pub struct X;
}
pub mod b {
    pub use crate::a::*;
    pub struct Y;
}
pub fn go() -> (a::Y, b::X) {
    let p = (a::Y, b::X);
//              ^ def: 8
//                    ^ def: 4
    p
}
pub fn bad() {
    let _ = a::Z; // ERROR cannot find value
}
