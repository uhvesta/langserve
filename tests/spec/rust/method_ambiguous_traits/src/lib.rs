// expressions/method-call: two traits at the same step are ambiguous until qualified.
pub trait A {
    fn id(&self) -> u8 {
        1
    }
}
pub trait B {
    fn id(&self) -> u16 {
        2
    }
}
pub struct S;
impl A for S {}
impl B for S {}
pub fn ok() {
    let a = A::id(&S);
//      ^ type: u8
    let b = <S as B>::id(&S);
//      ^ type: u16
}
pub fn bad() {
    S.id(); // ERROR multiple applicable items
}
