// items/traits: a supertrait's associated type is usable through the subtrait, with equality.
pub trait Base {
    type Out;
    fn out(&self) -> Self::Out;
}
pub trait Derived: Base {
    fn pair(&self) -> (Self::Out, Self::Out) {
        (self.out(), self.out())
    }
}
pub struct S;
impl Base for S {
    type Out = i32;
    fn out(&self) -> i32 {
        4
    }
}
impl Derived for S {}
pub fn sum<D: Derived<Out = i32>>(d: D) -> i32 {
    let (a, b) = d.pair();
//       ^ type: i32
    a + b
}
pub fn dynamic(d: &dyn Derived<Out = i32>) -> i32 {
    let v = d.out();
//      ^ type: i32
    v + sum(S)
}
