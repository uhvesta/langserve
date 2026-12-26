// visibility-and-privacy: inherent methods and associated consts are private by default.
pub mod m {
    pub struct S;
    impl S {
        fn hidden(&self) -> u8 {
            1
        }
        const SECRET: u8 = 2;
        pub(crate) fn shown(&self) -> u8 {
            self.hidden() + Self::SECRET
        }
    }
}
pub fn ok() -> u8 {
    m::S.shown()
}
pub fn bad_method() -> u8 {
    m::S.hidden() // ERROR private method
}
pub fn bad_const() -> u8 {
    m::S::SECRET // ERROR private associated constant
}
