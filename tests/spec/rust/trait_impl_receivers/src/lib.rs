// items/implementations: a method takes `self` and as many parameters as the trait says.
use std::pin::Pin;
pub trait T {
    fn by_ref(&self, a: u8) -> u8;
    fn by_mut(&mut self);
    fn pinned(self: Pin<&mut Self>);
    fn free(a: u8, b: u8);
    fn owned(self) -> u8;
}
pub struct Good;
impl T for Good {
    fn by_ref(self: &Self, _: u8) -> u8 {
        1
    }
    fn by_mut(self: &mut Self) {}
    fn pinned(self: Pin<&mut Self>) {}
    fn free(_: u8, (_b): u8) {}
    fn owned(mut self) -> u8 {
        self = Good;
        let _ = self;
        1
    }
}
pub struct Bad;
impl T for Bad {
    fn by_ref(&self) -> u8 { // ERROR parameter
        1
    }
    fn by_mut(&self) {} // ERROR incompatible type for trait
    fn pinned(_: u8) {} // ERROR self
    fn free(&self, _: u8, _: u8) {} // ERROR self
    fn owned(&self) -> u8 { // ERROR incompatible type for trait
        1
    }
}
pub trait Typed {
    const C: u8;
    fn put(&self, a: u8);
}
impl Typed for Good {
    const C: u8 = 1;
    fn put(&self, _: u8) {}
}
impl Typed for Bad {
    const C: u16 = 1; // ERROR incompatible type for trait
    fn put(&self, _: i8) {} // ERROR incompatible type for trait
}
pub struct Of<T>(pub T);
impl Of<u8> {
    pub fn name(&self) {}
}
impl Of<u16> {
    pub fn name(&self) {}
    pub fn twice(&self) {} // ERROR duplicate definitions
}
impl Of<u16> {
    pub fn twice(&self) {}
}
