// expressions/method-call: inherent methods at an earlier deref step hide later ones.
use std::ops::Deref;
pub struct Inner;
impl Inner {
    pub fn who(&self) -> u8 {
        1
    }
    pub fn only_inner(&self) -> char {
        'i'
    }
}
pub struct Outer(pub Inner);
impl Outer {
    pub fn who(&self) -> u16 {
        2
    }
}
impl Deref for Outer {
    type Target = Inner;
    fn deref(&self) -> &Inner {
        &self.0
    }
}
pub fn go(o: &&Box<Outer>) {
    let a = o.who();
//      ^ type: u16
    let b = o.only_inner();
//      ^ type: char
    let c = (***o).0.who();
//      ^ type: u8
}
