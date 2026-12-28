// items/traits, dyn compatibility: what keeps a trait from having objects, and what does not.
use std::rc::Rc;
pub struct Held<T: ?Sized>(pub Box<T>);
pub trait Fine {
    type Out;
    fn shared(self: Rc<Self>);
    fn boxed(self: Box<Self>) -> Self::Out;
    fn owned(self);
    fn by_life<'a>(&'a self, x: &'a u8) -> &'a u8;
    fn other(&self, o: &dyn Fine<Out = u8>);
    fn made() -> u8
    where
        Self: Sized;
}
pub fn ok(_: &dyn Fine<Out = u8>, _: Held<dyn Fine<Out = u8>>, _: Box<dyn Iterator<Item = u8>>) {}
pub fn untold(_: &dyn Fine) {} // ERROR the value of the associated type must be specified
pub fn untold_std(_: Box<dyn Iterator>) {} // ERROR the value of the associated type must be specified
pub trait Constant {
    const N: u8;
}
pub trait Free {
    fn make() -> u8;
}
pub trait Twin {
    fn same(&self, other: &Self) -> bool;
}
pub trait Pairs {
    fn both(&self) -> Option<Self>
    where
        Self: Sized;
}
pub fn bad_const(_: &dyn Constant) {} // ERROR not dyn compatible
pub fn bad_free(_: &dyn Free) {} // ERROR not dyn compatible
pub fn bad_twin(_: &dyn Twin) {} // ERROR not dyn compatible
pub fn fine_pairs(_: &dyn Pairs) {}
