// types: trait method on Range<i32> through a bounded impl resolves its associated return type (from rayon).
use core::ops::Range;
pub trait RangeInt: Copy {}
impl RangeInt for i32 {}
pub struct Iter<T>(pub Range<T>);
pub trait IntoPar {
    type Iter;
    fn into_par(self) -> Self::Iter;
}
impl<T: RangeInt> IntoPar for Range<T> {
    type Iter = Iter<T>;
    fn into_par(self) -> Iter<T> { Iter(self) }
}
pub fn go() -> Iter<i32> {
    let it = (1..10).into_par();
//      ^ type: Iter<i32>
    it
}
