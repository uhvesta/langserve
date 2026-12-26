// items/implementations: two impls that could apply to one type overlap.
pub trait T {}
impl<X: Clone> T for X {}
impl T for u8 {} // ERROR conflicting implementations
pub trait U {}
impl U for u8 {}
impl U for u16 {}
impl<X> U for Vec<X> {}
impl U for Vec<u8> {} // ERROR conflicting implementations
pub struct S;
impl S {
    pub fn a(&self) {} // ERROR duplicate definitions
}
impl S {
    pub fn a(&self) {}
}
