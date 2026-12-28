// A function next to a type of its name that is passed on: the name is first of all the type's.
pub mod raw {
    pub struct Ident {
        pub n: u8,
    }
}
pub mod ident {
    pub use crate::raw::Ident;
    #[allow(non_snake_case)]
    pub fn Ident(x: u8) -> u8 {
        x
    }
}
use ident::Ident;
pub fn go(i: &Ident) -> u8 {
    let n = i;
//      ^ type: &Ident
    n.n
}
