// names/namespaces: a braced struct leaves the value namespace free; a tuple struct does not.
#[allow(non_snake_case)]
pub mod braced {
    pub struct S {
        pub a: i8,
    }
    pub fn S() -> S {
        S { a: 1 }
    }
    pub fn go() -> i8 {
        let x = S();
//          ^ type: S
//              ^ def: 7
        x.a
    }
}
pub mod tupled {
    pub struct T(pub i8);
    pub fn T() {} // ERROR defined multiple times
}
pub mod unit {
    pub struct U;
    pub static U: u8 = 0; // ERROR defined multiple times
}
