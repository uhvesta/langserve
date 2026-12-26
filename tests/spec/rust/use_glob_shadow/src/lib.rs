// items/use-declarations: a declared item and a named import both win over a glob.
pub mod a {
    pub fn f() -> u8 {
        1
    }
    pub fn g() -> u8 {
        2
    }
    pub fn h() -> u8 {
        3
    }
}
pub mod b {
    pub fn f() -> u16 {
        1
    }
    pub fn g() -> u16 {
        2
    }
}
pub mod c {
    use crate::a::*;
    use crate::b::g;
    pub fn f() -> u32 {
        1
    }
    pub fn go() {
        let x = f();
//          ^ type: u32
//              ^ def: 24
        let y = g();
//          ^ type: u16
//              ^ def: 17
        let z = h();
//          ^ type: u8
    }
}
