// types/traits: soft subtrait and supertrait methods do not cancel each other out.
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
mod inner {
    pub trait ParIter: Sized {
        type Item;
        fn eq(self, _other: Self) -> bool {
            true
        }
    }
    pub trait IndexedParIter: ParIter {
        fn eq(self, _other: Self) -> bool {
            true
        }
    }
}
use inner::IndexedParIter;

impl<T: RangeInt> IntoParIter for core::ops::Range<T> {
    type Iter = Iter<T>;
    fn into_par_iter(self) -> Iter<T> {
        Iter(self)
    }
}
impl<T: RangeInt> inner::ParIter for Iter<T> {
    type Item = T;
    fn eq(self, _other: Self) -> bool {
        true
    }
}
impl<T: RangeInt> IndexedParIter for Iter<T> {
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
