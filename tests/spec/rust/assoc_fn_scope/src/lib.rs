// `u64::from` is `From`'s, whatever trait of another module has a `from` for `u64`.
mod private {
    pub trait Identifier<'de, E> {
        fn from(self) -> E;
    }
    impl<'de, E: Default> Identifier<'de, E> for u64 {
        fn from(self) -> E {
            E::default()
        }
    }
}
pub fn a(b: u8, size: u64) -> u64 {
    let x = u64::from(b - 1);
//      ^ type: u64
    x + size
}
pub fn c(b: u8) {
    let _: &str = u64::from(b); // ERROR
}
