// types: where-clause on wrapper struct `Wrap<T>: Par` resolves `IntoPar::into_par` on `Range<i32>` (from rayon).
use core::ops::Range;
pub struct Wrap<T>(pub Range<T>);
pub trait Par { type Item; }
impl Par for Wrap<i32> { type Item = i32; }
pub trait IntoPar { type Iter; fn into_par(self) -> Self::Iter; }
impl<T> IntoPar for Range<T> where Wrap<T>: Par {
    type Iter = Wrap<T>;
    fn into_par(self) -> Self::Iter { Wrap(self) }
}
pub fn go() -> Wrap<i32> {
    let w = (1..10).into_par();
//      ^ type: Wrap<i32>
    w
}
