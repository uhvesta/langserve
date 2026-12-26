// macros-by-example: macro_export puts the macro at the crate root; pub(crate) use gives a path.
pub mod inner {
    #[macro_export]
    macro_rules! exported {
        () => {
            1u8
        };
    }
    macro_rules! shared {
        () => {
            2u8
        };
    }
    pub(crate) use shared;
}
pub mod other {
    pub fn go() -> u8 {
        crate::exported!() + crate::inner::shared!()
    }
    pub fn bad() -> u8 {
        crate::inner::exported!() // ERROR cannot find macro at that path
    }
}
