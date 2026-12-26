// expressions/method-call: by-value candidates come before &T, so a trait by value beats &self inherent.
pub struct S;
pub trait ByValue {
    fn tag(self) -> u16;
}
impl ByValue for S {
    fn tag(self) -> u16 {
        2
    }
}
impl S {
    pub fn tag(&self) -> u8 {
        1
    }
}
pub fn go() {
    let a = S.tag();
//      ^ type: u16
    let r = &S;
    let b = r.tag();
//      ^ type: u8
}
