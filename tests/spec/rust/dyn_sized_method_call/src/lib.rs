// types/trait-object: a method with where Self: Sized cannot be called on the trait object.
pub trait T {
    fn only_sized(&self) -> u8
    where
        Self: Sized,
    {
        1
    }
    fn any(&self) -> u8 {
        2
    }
}
pub struct S;
impl T for S {}
pub fn go() -> u8 {
    S.only_sized() + (&S as &dyn T).any()
}
pub fn bad(t: &dyn T) -> u8 {
    t.only_sized() // ERROR method cannot be invoked on a trait object
}
