// names: a trait method needs its trait in scope, except through a bound or a trait object.
pub mod t {
    pub trait Hidden {
        fn hidden(&self) -> u8 {
            1
        }
    }
    pub struct S;
    impl Hidden for S {}
}
pub fn bound<X: t::Hidden>(x: X) -> u8 {
    x.hidden()
}
pub fn object(x: &dyn t::Hidden) -> u8 {
    x.hidden()
}
pub fn bad() -> u8 {
    t::S.hidden() // ERROR no method found
}
