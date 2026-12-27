// types/traits: a real soft impl beats pure macro-based impl doubt from prelude traits.
pub struct Iter<T>(core::ops::Range<T>);
pub trait RangeInt {}
macro_rules! ri {
    ($t:ty) => {
        impl RangeInt for $t {}
    };
}
ri!(i32);
ri!(u32);

pub trait IntoParIter {
    type Iter;
    fn into_par_iter(self) -> Self::Iter;
}
pub trait ParIter: Sized {
    type Item;
    fn eq(self, _other: Self) -> bool {
        true
    }
}

impl<T: RangeInt> IntoParIter for core::ops::Range<T> {
    type Iter = Iter<T>;
    fn into_par_iter(self) -> Iter<T> {
        Iter(self)
    }
}
impl<T: RangeInt> ParIter for Iter<T> {
    type Item = T;
    fn eq(self, _other: Self) -> bool {
        true
    }
}

pub fn go() -> bool {
    let a = (0..10).into_par_iter();
    let r = a.eq((0..10).into_par_iter());
//      ^ type: bool
    r
}
