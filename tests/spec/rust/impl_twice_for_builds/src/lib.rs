// types: a trait implemented twice, for builds with and without a feature, still gives its associated type (from smallvec's `Array`).
use std::ops::Deref;

pub trait Array {
    type Item;
}

#[cfg(feature = "const_generics")]
impl<T, const N: usize> Array for [T; N] {
    type Item = T;
}

#[cfg(not(feature = "const_generics"))]
macro_rules! impl_array(
    ($($size:expr),+) => { $( impl<T> Array for [T; $size] { type Item = T; } )+ }
);

#[cfg(not(feature = "const_generics"))]
impl_array!(0, 1, 2, 4);

pub struct Small<A: Array>(pub Vec<A::Item>);

impl<A: Array> Deref for Small<A> {
    type Target = [A::Item];
    fn deref(&self) -> &[A::Item] {
        &self.0
    }
}

pub struct Info {
    pub name: String,
}

pub fn f(x: Small<[Info; 1]>) -> usize {
    let first = &x[0];
//      ^ type: &Info
    let names = x.iter().map(|i| i.name.len()).sum::<usize>();
//                            ^ type: &Info
    names + first.name.len()
}
