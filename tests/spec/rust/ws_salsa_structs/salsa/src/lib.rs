pub use salsa_macros::{input, interned, tracked};
pub trait Database {}
pub trait Setter {
    type FieldTy;
    fn to(self, value: Self::FieldTy);
}
pub struct Slot<T>(pub T);
impl<T> Setter for Slot<T> {
    type FieldTy = T;
    fn to(self, _value: T) {}
}
pub mod plumbing {
    pub mod interned {
        pub trait Lookup<O> {}
        impl<T> Lookup<T> for T {}
        impl Lookup<String> for &str {}
    }
}
