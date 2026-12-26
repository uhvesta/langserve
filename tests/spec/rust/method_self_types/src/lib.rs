// items/associated-items: self may be Box<Self>, Rc<Self> or &Rc<Self>, found by deref steps.
use std::rc::Rc;
pub struct N(pub u8);
impl N {
    pub fn boxed(self: Box<Self>) -> u8 {
        self.0
    }
    pub fn shared(self: &Rc<Self>) -> Rc<Self> {
        self.clone()
    }
}
pub fn go() {
    let a = Box::new(N(1)).boxed();
//      ^ type: u8
    let r = Rc::new(N(2));
    let s = r.shared();
//      ^ type: Rc<N>
}
pub fn bad() {
    N(1).boxed(); // ERROR no method found
}
