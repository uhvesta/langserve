// expressions/method-call: at one step inherent wins; a path call also prefers the inherent item.
pub trait T {
    fn f(&self) -> u8 {
        0
    }
    fn g() -> u8 {
        0
    }
}
pub struct S;
impl T for S {}
impl S {
    pub fn f(&self) -> i8 {
        1
    }
    pub fn g() -> i16 {
        2
    }
}
pub fn go() {
    let a = S.f();
//      ^ type: i8
    let b = S::g();
//      ^ type: i16
    let c = <S as T>::g();
//      ^ type: u8
    let d = T::f(&S);
//      ^ type: u8
}
