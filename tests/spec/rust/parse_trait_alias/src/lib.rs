// An alias of traits, in what this build leaves out: it is read all the same.
#[cfg(any())]
pub trait A = Clone where Self: Copy;
pub trait B: Clone {}
pub fn f<T: B>(t: T) -> T { t.clone() }
