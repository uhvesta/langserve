// items: parameters used in ways that are easy to miss, discriminants that never meet, and what is wrong with each.
use std::marker::PhantomData;
pub struct Order<'a, T: 'a, const N: usize>(pub &'a [T; 2]);
pub struct Tagged<T>
where
    T: Clone,
{
    pub f: fn() -> PhantomData<T>,
}
#[derive(Clone)]
pub enum Deep<'a, T> {
    A(Vec<Option<&'a T>>),
    B,
}
pub struct Bounded<T: Iterator<Item = U>, U>(pub T, pub PhantomData<U>);
pub struct OnlyBound<T: Iterator<Item = U>, U>(pub T);
pub trait Has<'db> {
    type Id;
}
pub struct Visit<'db, T: Has<'db>> {
    pub item: T,
    pub id: Option<T::Id>,
}
pub struct Calls<O, F: FnOnce() -> O>(pub F);
pub struct Turned<T: Into<U>, U>(pub T); // ERROR never used
#[repr(i8)]
pub enum Signed {
    Low = -128,
    Next,
    High = 0x7F,
}
#[repr(i8)]
pub enum Past {
    High = 127,
    More, // ERROR enum discriminant overflowed
}
pub const BASE: isize = 4;
pub enum Computed {
    A = BASE,
    B,
    C = 1,
}
pub enum Twice { // ERROR discriminant value used twice
    A = 0x1_0,
    B = 16,
}
pub trait Tr<'a, T> {
    type Out<U>;
    fn m<'b, V>(&'a self, v: &'b V, t: T);
    fn again<'a>(&self); // ERROR shadows
}
pub fn twice<T, T>() {} // ERROR already used
pub struct Def<T, U = T>(pub T, pub U);
pub type Short<T> = Def<T>;
pub fn args(_: Def<u8>, _: &Def<u8, u16>, _: Short<u8>, _: Order<'_, u8, 3>, _: Order<u8, 3>) {}
pub fn few(_: &Def) {} // ERROR missing generics
pub fn many(_: Short<u8, u8>) {} // ERROR takes 1 generic argument
pub fn in_bound<T: Into<Def<u8>>>(t: T) -> Def<u8> {
    t.into()
}
// A constant parameter may have a default as a type may.
pub struct Arena<const ALIGN: usize = 1>;
pub struct Both<T = u8, const N: usize = { 1 + 1 }>(pub [T; N]);
pub struct Half<const N: usize, const M: usize = 2>(pub [[u8; N]; M]);
pub struct Need<const N: usize>(pub [u8; N]);
pub fn left_out(_: &Arena, _: &Both, _: &Both<u16>, _: Half<3>, _: &Arena<8>) -> Option<Arena> {
    None
}
pub fn not_left_out(_: &Need) {} // ERROR missing generics
pub fn nor_this(_: &Half) {} // ERROR missing generics
