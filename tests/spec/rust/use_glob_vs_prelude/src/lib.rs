// items/use-declarations: a glob import shadows a standard prelude name.
pub mod m {
    pub struct Vec {
        pub len: u8,
    }
    pub struct String;
}
pub mod n {
    use crate::m::*;
    pub fn go(v: Vec) -> u8 {
        let n = v.len;
//          ^ type: u8
        let _s: String = String;
        n
    }
}
