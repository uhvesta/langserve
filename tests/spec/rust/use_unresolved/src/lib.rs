// items/use-declarations: unresolved imports are reported at the imported name.
pub mod a {
    pub struct S;
    pub mod inner {}
}
use a::{
    S,
    Missing, // ERROR unresolved import
};
use a::inner::deeper::X; // ERROR unresolved import
pub fn go() -> S {
    S
}
