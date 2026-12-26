// items/implementations: an impl method may be more general than declared but not stricter.
pub trait T {
    fn f<X: Clone + Default>(x: X);
    fn g<X>(x: X);
    fn h(&self);
}
pub struct A;
impl T for A {
    fn f<X: Clone>(_: X) {}
    fn g<X: Clone>(_: X) {} // ERROR impl has stricter requirements
    fn h(&mut self) {} // ERROR incompatible method receiver
}
