// macros-by-example: a macro defined in a module is gone after it unless the module is macro_use.
#[macro_use]
pub mod kept {
    macro_rules! seen {
        () => {
            1
        };
    }
}
pub mod dropped {
    macro_rules! unseen {
        () => {
            2
        };
    }
    pub fn inside() -> u8 {
        unseen!()
    }
}
pub fn go() -> u8 {
    seen!()
}
pub fn bad() -> u8 {
    unseen!() // ERROR cannot find macro
}
