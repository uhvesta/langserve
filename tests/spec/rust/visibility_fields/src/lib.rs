// visibility-and-privacy: private fields block literals, patterns, updates and access from outside.
pub mod m {
    #[derive(Default)]
    pub struct S {
        pub a: u8,
        b: u8,
    }
    pub mod child {
        pub fn peek(s: super::S) -> u8 {
            s.b
        }
    }
}
pub fn ok(s: m::S) -> u8 {
    let m::S { a, .. } = s;
    a
}
pub fn access(s: m::S) -> u8 {
    s.b // ERROR private field
}
