// paths: a name found in the wrong namespace or kind is an error.
pub mod m {}
pub struct S {
    pub a: u8,
}
pub enum E {
    V,
}
pub fn a() {
    let _ = m; // ERROR expected value, found module
}
pub fn b() {
    let _ = S; // ERROR expected value, found struct
}
pub fn c(_: m) {} // ERROR expected type, found module
pub fn d() {
    E(); // ERROR expected function, found enum
}
pub fn e() {
    let _ = E::W; // ERROR no variant
}
pub fn f<T>() {
    let _ = T; // ERROR expected value, found type parameter
}
