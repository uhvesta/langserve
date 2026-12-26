use std::mem::ManuallyDrop;
pub struct NoDrop<T: ?Sized>(ManuallyDrop<T>);
impl<T> NoDrop<T> { pub fn new(t: T) -> Self { NoDrop(ManuallyDrop::new(t)) } }
pub trait It<'a>: Iterator<Item = &'a u8> {}
impl<'a> It<'a> for std::slice::Iter<'a, u8> {}
pub struct Iter<'a> { inner: Box<NoDrop<dyn It<'a> + 'a>> }
pub fn f(v: &[u8]) -> Iter<'_> { Iter { inner: Box::new(NoDrop::new(v.iter())) } }
impl<'a> Iter<'a> { pub fn n(&self) -> usize { std::mem::size_of_val(&self.inner) } }
