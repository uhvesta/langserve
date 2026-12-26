// items/use-declarations: use path::{self} imports only the type namespace entry.
#[allow(non_snake_case)]
pub mod a {
    pub mod thing {
        pub const X: u8 = 1;
    }
    pub fn thing() -> u16 {
        2
    }
}
pub mod plain {
    use crate::a::thing;
    pub fn go() -> u16 {
        thing() + u16::from(thing::X)
    }
}
pub mod only_mod {
    use crate::a::thing::{self};
    pub fn go() -> u16 {
        let x = thing::X;
        thing() // ERROR expected function, found module
    }
}
