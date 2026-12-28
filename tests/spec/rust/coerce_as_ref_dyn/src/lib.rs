// What `as_ref` gives is what the `Arc` holds, and that goes to the trait object.
use std::sync::Arc;
pub trait Tr {
    fn go(&self) -> u8;
}
pub struct Im;
impl Tr for Im {
    fn go(&self) -> u8 {
        1
    }
}
pub struct No;
pub fn want(t: &dyn Tr) -> u8 {
    t.go()
}
pub fn good(x: Arc<Im>) -> u8 {
    want(x.as_ref())
}
pub fn bad(x: Arc<No>) -> u8 {
    want(x.as_ref()) // ERROR `No` is no `Tr`
}
