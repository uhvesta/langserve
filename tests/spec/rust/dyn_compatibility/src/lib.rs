// items/traits, dyn compatibility: generic methods and Self returns need where Self: Sized.
pub trait Fine {
    fn make() -> Self
    where
        Self: Sized;
    fn pick<T>(&self, t: T) -> T
    where
        Self: Sized;
    fn name(&self) -> u8;
}
pub trait Generic {
    fn pick<T>(&self, t: T) -> T;
}
pub trait Returns {
    fn dup(&self) -> Self;
}
pub fn ok(f: &dyn Fine) -> u8 {
    f.name()
}
pub fn bad_generic(_: &dyn Generic) {} // ERROR trait is not dyn compatible
pub fn bad_self(_: Box<dyn Returns>) {} // ERROR trait is not dyn compatible
pub fn bad_sized(_: &dyn Clone) {} // ERROR trait is not dyn compatible
