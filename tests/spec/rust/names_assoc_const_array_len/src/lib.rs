// types: associated const array lengths `Foo::SIZE` and `Self::MAX` evaluate to `[u8; 4]` and `[u8; 20]`.
pub struct Foo;

impl Foo {
    pub const SIZE: usize = 4;
    pub const MAX: usize = 20;
    pub fn make(&self) -> [u8; Self::MAX] {
        let b: [u8; Self::MAX] = [0u8; Self::MAX];
//          ^ type: [u8; 20]
        b
    }
}

pub fn f() -> [u8; Foo::SIZE] {
    let buf: [u8; Foo::SIZE] = [0u8; Foo::SIZE];
//      ^ type: [u8; 4]
    buf
}

pub fn go() -> ([u8; 20], [u8; 4]) {
    (Foo.make(), f())
}
